#!/usr/bin/env python3
"""Collect public GitHub data, produce a disposable current edition and minimal history."""
import argparse, json, os, re, subprocess, sys, tempfile, time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from aggregate import aggregate

ACTOR = "login avatarUrl ... on User { id name } __typename"
PAGE = "pageInfo { hasNextPage endCursor }"
REVIEW = f"author {{ {ACTOR} }} submittedAt state"
COMMENT = f"author {{ {ACTOR} }} createdAt body"
FIELDS = {"reviews": REVIEW, "comments": COMMENT, "files": "path", "labels": "name"}

def actor(a):
    if not a: return None
    return {"id":a.get("id"),"login":a["login"],"name":a.get("name"),"avatar":a.get("avatarUrl"),"kind":a.get("__typename")}

class GitHub:
    def __init__(self, token):
        if not token: raise RuntimeError("GH_TOKEN or GITHUB_TOKEN is required")
        self.token=token
    def query(self, query, variables=None):
        req=Request("https://api.github.com/graphql",data=json.dumps({"query":query,"variables":variables or {}}).encode(),
                    headers={"Authorization":"Bearer "+self.token,"Content-Type":"application/json","User-Agent":"kserve-yearbook","Accept":"application/json"})
        for attempt in range(6):
            try:
                with urlopen(req,timeout=90) as response:
                    payload=json.load(response)
                if payload.get("errors"):
                    errors=payload["errors"]
                    if any(e.get("type")=="RATE_LIMITED" for e in errors):
                        if attempt==5: raise RuntimeError(str(errors))
                        time.sleep(60*(attempt+1)); continue
                    raise RuntimeError("GraphQL failed: "+json.dumps(errors))
                return payload["data"]
            except HTTPError as e:
                if e.code not in (403,429,500,502,503,504) or attempt==5: raise
                delay=max(2**attempt,int(e.headers.get("Retry-After","0") or 0))
                if e.headers.get("X-RateLimit-Remaining")=="0":
                    delay=max(delay,int(e.headers.get("X-RateLimit-Reset","0"))-int(time.time())+2)
                print(f"GitHub {e.code}; retrying in {delay}s",flush=True); time.sleep(min(delay,900))
            except (TimeoutError,URLError):
                if attempt==5: raise
                time.sleep(2**attempt)

def pages(api, repo, field, selection, order=""):
    owner,name=repo.split("/")
    cursor=None
    while True:
        q=f"""query($owner:String!, $name:String!, $cursor:String) {{
          repository(owner:$owner,name:$name) {{
            {field}(first:100,after:$cursor{order}) {{ nodes {{ {selection} }} {PAGE} }}
          }}
        }}"""
        data=api.query(q,{"owner":owner,"name":name,"cursor":cursor})
        if not data.get("repository"): raise RuntimeError(f"Cannot read {repo}")
        p=data["repository"][field]
        yield from p["nodes"]
        if not p["pageInfo"]["hasNextPage"]: break
        cursor=p["pageInfo"]["endCursor"]

def remaining(api, node_id, field, conn, node_type="PullRequest"):
    nodes=list(conn["nodes"])
    while conn["pageInfo"]["hasNextPage"]:
        q=f"""query($id:ID!,$cursor:String) {{ node(id:$id) {{ ... on {node_type} {{
          {field}(first:100,after:$cursor) {{ nodes {{ {FIELDS[field]} }} {PAGE} }}
        }} }} }}"""
        data=api.query(q,{"id":node_id,"cursor":conn["pageInfo"]["endCursor"]})
        conn=data["node"][field]
        nodes.extend(conn["nodes"])
    return nodes

def enrich(api, prs):
    for i in range(0,len(prs),8):
        batch=prs[i:i+8]
        vars={f"id{j}":r["id"] for j,r in enumerate(batch)}
        decl=",".join(f"$id{j}:ID!" for j in range(len(batch)))
        fields=" ".join(f"{k}(first:40) {{ nodes {{ {v} }} {PAGE} }}" for k,v in FIELDS.items())
        selections=" ".join(f"p{j}:node(id:$id{j}) {{ ... on PullRequest {{ additions deletions {fields} }} }}" for j in range(len(batch)))
        data=api.query(f"query({decl}) {{ {selections} }}",vars)
        for j,pr in enumerate(batch):
            n=data[f"p{j}"]
            if not n: raise RuntimeError(f"Missing PR {pr['key']}")
            pr.update(additions=n["additions"],deletions=n["deletions"])
            pr["files"]=[x["path"] for x in remaining(api,pr["id"],"files",n["files"])]
            pr["labels"]=[x["name"] for x in remaining(api,pr["id"],"labels",n["labels"])]
            pr["reviews"]=[{"actor":actor(e["author"]),"date":e["submittedAt"],"state":e["state"]} for e in remaining(api,pr["id"],"reviews",n["reviews"])]
            pr["comments"]=[{"actor":actor(e["author"]),"date":e["createdAt"],"body":e["body"]} for e in remaining(api,pr["id"],"comments",n["comments"])]
        if i%80==0: print(f"Enriched {min(i+8,len(prs))}/{len(prs)} PRs",flush=True)

def assign_releases(repo, prs, releases, start, end):
    """Attribute each in-year merge to its earliest verifiable stable release in this window."""
    candidates=[p for p in prs if p.get("merge_oid") and p.get("merged") and start<=p["merged"]<=end]
    by_oid={}
    for p in candidates: by_oid.setdefault(p["merge_oid"],[]).append(p)
    if not candidates or not releases: return True
    try:
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["git","clone","--quiet","--bare","--filter=blob:none",f"https://github.com/{repo}.git",tmp],check=True,timeout=300)
            for release in sorted(releases,key=lambda r:r["publishedAt"]):
                tag=release["tagName"]
                if not by_oid: break
                out=subprocess.check_output(["git","-C",tmp,"rev-list",f"refs/tags/{tag}","--"],text=True,timeout=90)
                for oid in set(out.splitlines()) & by_oid.keys():
                    remaining_prs=[]
                    for p in by_oid[oid]:
                        if p["merged"]<=release["publishedAt"]: p["release"]=repo+"@"+tag
                        else: remaining_prs.append(p)
                    if remaining_prs: by_oid[oid]=remaining_prs
                    else: by_oid.pop(oid)
        return True
    except (subprocess.SubprocessError,OSError) as e:
        print(f"Release reachability unavailable for {repo}: {e}",file=sys.stderr)
        for p in candidates: p.pop("release",None)
        return False

def collect(api, config, start, end, with_releases=True):
    prs=[]; issues=[]; release_ok=with_releases; stable_release_count=0
    for repo in config["repositories"]:
        print("Reading "+repo,flush=True)
        repo_prs=[]
        for n in pages(api,repo,"pullRequests",f"id number title url author {{ {ACTOR} }} createdAt updatedAt mergedAt mergeCommit {{ oid }}"):
            if n["createdAt"]>end: continue
            repo_prs.append(dict(id=n["id"],key=f"{repo}#{n['number']}",repo=repo,title=n["title"],url=n["url"],author=actor(n["author"]),
                created=n["createdAt"],updated=n["updatedAt"],merged=n["mergedAt"],merge_oid=(n.get("mergeCommit") or {}).get("oid")))
        relevant=[pr for pr in repo_prs if pr["updated"]>=start or (pr["merged"] and pr["merged"]>=start)]
        print(f"{len(repo_prs)} historical PRs, {len(relevant)} active candidates",flush=True)
        enrich(api,relevant)
        prs.extend(repo_prs)
        # Descending issue creation means pagination can stop once before this edition.
        for n in pages(api,repo,"issues",f"id number createdAt author {{ {ACTOR} }} labels(first:40) {{ nodes {{ name }} {PAGE} }}",",orderBy:{field:CREATED_AT,direction:DESC}"):
            if n["createdAt"]<start: break
            if n["createdAt"]<=end: issues.append(dict(key=f"{repo}#{n['number']}",created=n["createdAt"],author=actor(n["author"]),labels=[x["name"] for x in remaining(api,n["id"],"labels",n["labels"],"Issue")]))
        if with_releases:
            releases=[r for r in pages(api,repo,"releases","tagName publishedAt isDraft isPrerelease")
                      if r["publishedAt"] and start<=r["publishedAt"]<=end and not r["isDraft"] and not r["isPrerelease"]]
            stable_release_count+=len(releases)
            release_ok=assign_releases(repo,repo_prs,releases,start,end) and release_ok
    result=aggregate(prs,issues,config["components"],start,end,release_ok)
    if with_releases: result["community"]["stable_releases"]=stable_release_count
    return result

def write_json(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--year",type=int,default=datetime.now(timezone.utc).year)
    p.add_argument("--out",type=Path,default=Path("site/data"))
    p.add_argument("--archive",type=Path,default=Path("build/history.json"))
    p.add_argument("--skip-releases",action="store_true")
    args=p.parse_args()
    now=datetime.now(timezone.utc)
    if not 2008<=args.year<=now.year: p.error("Year must be between 2008 and the current year")
    start=f"{args.year}-01-01T00:00:00Z"
    end=min(now,datetime(args.year+1,1,1,tzinfo=timezone.utc).replace(microsecond=0)-timedelta(seconds=1)).isoformat(timespec="seconds").replace("+00:00","Z")
    config=json.loads(Path(__file__).with_name("config.json").read_text())
    edition=collect(GitHub(os.getenv("GH_TOKEN") or os.getenv("GITHUB_TOKEN")),config,start,end,not args.skip_releases)
    meta={"schema":1,"year":args.year,"from":start,"as_of":end,"repositories":config["repositories"],"demo":False}
    if not edition["people"]: raise RuntimeError("No contributors collected; refusing to publish an empty edition")
    edition["meta"]=meta
    write_json(args.out/"edition.json",edition)
    history={"meta":meta,"community":edition["community"],"boards":edition["boards"],
             "newcomers":[{k:r[k] for k in ("id","login","name","avatar","first")} for r in edition["people"] if r["newcomer"]]}
    write_json(args.archive,history)
    print(f"Collected {len(edition['people'])} contributors; history snapshot {args.archive.stat().st_size} bytes")
if __name__=="__main__": main()
