"""Pure, deterministic aggregation. All timestamps are UTC ISO-8601."""
from collections import Counter, defaultdict
import math
import re

COMMAND = re.compile(r"^\s*/(?:lgtm|approve)(?:\s*$|\s+[^\r\n]+$)", re.M | re.I)
CANCEL = re.compile(r"^\s*/(?:lgtm|approve)\s+cancel\s*$", re.M | re.I)

def human(a):
    return bool(a and a.get("id") and a.get("login") and a.get("kind", "User") == "User" and not a["login"].lower().endswith("[bot]"))

def components(pr, config):
    repo = pr["repo"]
    if repo.endswith("/website"):
        return ["Documentation"]
    if repo.endswith("/community"):
        return ["Community"]
    matches = set()
    for path in pr.get("files", []):
        hits = [name for name, patterns in config.items() if any(re.search(p, path) for p in patterns)]
        if "LLM inference" in hits and "InferenceService" in hits:
            hits.remove("InferenceService")
        matches.update(hits)
    return sorted(matches) or ["Other contributions"]

def aggregate(prs, issues, config, start, end, releases_available=False):
    profiles = {}
    first = {}
    def in_year(t):
        return bool(t and start <= t <= end)
    def remember(actor):
        if not human(actor):
            return None
        uid = actor["id"]
        p = profiles.setdefault(uid, dict(id=uid, login=actor["login"], name=actor.get("name") or actor["login"],
             avatar=actor.get("avatar"), merged=set(), opened=set(), reviewed=set(), approved=set(), issues=set(),
             weeks=set(), collaborators=Counter(), newcomers=set(), components=Counter(), releases=set(),
             additions=0, deletions=0, first_reviewer=None, earliest_activity=None))
        return p
    def activity(p, date):
        if not p or not in_year(date):
            return
        from datetime import datetime
        y, w, _ = datetime.fromisoformat(date.replace("Z","+00:00")).isocalendar()
        p["weeks"].add((y,w))
        if p["earliest_activity"] is None or date < p["earliest_activity"]:
            p["earliest_activity"] = date
    # First merged PR cohort uses every repository's historical PR metadata.
    for pr in prs:
        a = pr.get("author")
        t = pr.get("merged")
        if human(a) and t and t <= end:
            old = first.get(a["id"])
            if old is None or (t,pr["key"]) < (old["merged"],old["key"]):
                first[a["id"]] = pr
    cohort = {uid for uid, pr in first.items() if in_year(pr["merged"])}
    for pr in prs:
        key = pr["key"]
        author = pr.get("author")
        a = remember(author) if in_year(pr.get("created")) or in_year(pr.get("merged")) else None
        areas = components(pr, config)
        if a and in_year(pr.get("created")):
            a["opened"].add(key); activity(a, pr["created"])
        if a and in_year(pr.get("merged")):
            a["merged"].add(key); activity(a, pr["merged"]); a["components"].update(areas)
            a["additions"] += pr.get("additions", 0); a["deletions"] += pr.get("deletions", 0)
            if pr.get("release"):
                a["releases"].add(pr["release"])
        reviewers = {}
        for e in pr.get("reviews", []):
            actor = e.get("actor")
            if not human(actor) or (human(author) and actor["id"] == author["id"]) or not in_year(e.get("date")):
                continue
            if e.get("state") == "PENDING":
                continue
            reviewers.setdefault(actor["id"], []).append(e)
        for e in pr.get("comments", []):
            actor = e.get("actor")
            if not human(actor) or (human(author) and actor["id"] == author["id"]) or not in_year(e.get("date")):
                continue
            if COMMAND.search(e.get("body", "")) and not CANCEL.search(e.get("body", "")):
                reviewers.setdefault(actor["id"], []).append(dict(e, state="PROW"))
        for uid, events in reviewers.items():
            p = remember(events[0]["actor"])
            p["reviewed"].add(key); p["components"].update(areas)
            for e in events:
                activity(p, e["date"])
            if any(e.get("state") in ("APPROVED", "PROW") for e in events):
                p["approved"].add(key)
            if human(author):
                p["collaborators"][author["login"]] += 1
                if author["id"] in cohort:
                    p["newcomers"].add(author["id"])
                if a:
                    a["collaborators"][p["login"]] += 1
        if a and first.get(a["id"], {}).get("key") == key:
            # Earliest submitted review on their first merged PR, independent of the year boundary.
            candidates = [e for e in pr.get("reviews", []) if human(e.get("actor")) and e["actor"]["id"] != a["id"] and e.get("date") and e["date"] <= end and e.get("state") != "PENDING"]
            if candidates:
                a["first_reviewer"] = min(candidates,key=lambda e:e["date"])["actor"]["login"]
    for issue in issues:
        if in_year(issue.get("created")) and human(issue.get("author")):
            p = remember(issue["author"]); p["issues"].add(issue["key"]); activity(p, issue["created"])
    rows = []
    for uid,p in profiles.items():
        if not p["weeks"]:
            continue
        f = first.get(uid)
        metrics = {k:len(p[k]) for k in ("merged","opened","reviewed","approved","issues","weeks","releases")}
        metrics.update(collaborators=len(p["collaborators"]), newcomers=len(p["newcomers"]), additions=p["additions"], deletions=p["deletions"])
        row = {k:p[k] for k in ("id","login","name","avatar","earliest_activity","first_reviewer")}
        row.update(stats=metrics, first={"date":f["merged"],"title":f["title"],"url":f["url"],"repo":f["repo"]} if f else None,
                   newcomer=uid in cohort, components=[{"name":n,"count":v} for n,v in p["components"].most_common(5)],
                   collaborators=[{"login":n,"count":v} for n,v in p["collaborators"].most_common(5)], ranks={}, badges=[])
        rows.append(row)
    rows.sort(key=lambda r:r["login"].lower())
    for metric in ("merged","reviewed"):
        eligible = [r for r in rows if r["stats"][metric]>0]
        frequencies = Counter(r["stats"][metric] for r in eligible)
        higher = 0; ranks = {}; percentiles = {}
        for value,count in sorted(frequencies.items(),reverse=True):
            ranks[value] = higher+1; higher += count; percentiles[value] = math.ceil(100*higher/len(eligible))
        for r in eligible:
            rank=ranks[r["stats"][metric]]
            r["ranks"][metric]={"rank":rank,"population":len(eligible),"top_percent":percentiles[r["stats"][metric]]}
    for r in rows:
        s=r["stats"]; ranks=r["ranks"]; badges=[]
        if r["newcomer"]: badges.append("First Step")
        if s["reviewed"] and ranks["reviewed"]["population"]>=10 and ranks["reviewed"]["top_percent"]<=10: badges.append("Review Champion")
        if s["merged"] and ranks["merged"]["population"]>=10 and ranks["merged"]["top_percent"]<=10: badges.append("Inference Builder")
        if s["newcomers"]>=3: badges.append("Helping Hand")
        if s["weeks"]>=30: badges.append("Constant Force")
        if len(r["components"])>=3: badges.append("Bridge Builder")
        if any(c["name"]=="Documentation" and c["count"]>=1 for c in r["components"]): badges.append("Knowledge Keeper")
        if any(c["name"]=="Tests & quality" and c["count"]>=1 for c in r["components"]): badges.append("Quality Guardian")
        if s["releases"]: badges.append("Release Builder")
        if s["reviewed"]: badges.append("Sharp Eyes")
        if s["merged"]: badges.append("Code Builder")
        if s["issues"]: badges.append("Problem Finder")
        r["badges"]=list(dict.fromkeys(badges)) or ["Open Source Explorer"]
    def board(metric):
        eligible=sorted((r for r in rows if r["stats"][metric]),key=lambda r:(-r["stats"][metric],r["login"].lower()))
        return [{"id":r["id"],"login":r["login"],"name":r["name"],"avatar":r["avatar"],"count":r["stats"][metric],"rank":r["ranks"][metric]["rank"]} for r in eligible[:20]]
    community={"contributors":len(rows),"newcomers":sum(r["newcomer"] for r in rows),"merged":sum(r["stats"]["merged"] for r in rows),"reviewed":sum(r["stats"]["reviewed"] for r in rows),"opened":sum(r["stats"]["opened"] for r in rows),"issues_opened":sum(r["stats"]["issues"] for r in rows),
               "review_definition":"Unique reviewer–PR pairs with a submitted review or positive Prow command; excludes self-reviews and bots.",
               "newcomer_definition":"First observed merged PR in configured repositories, not necessarily first open-source contribution.",
               "release_data_available":releases_available}
    return {"people":rows,"community":community,"boards":{"merged":board("merged"),"reviewed":board("reviewed")}}
