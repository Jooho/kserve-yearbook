"""Public, deterministic achievement rules. Titles are celebratory, not role assignments."""
RULES = [
    ("First Step", "🌱", "First observed merged PR in the configured repositories this year."),
    ("Rising Star", "🏅", "First Step plus at least 3 merged PRs and 4 active weeks."),
    ("Pillar of KServe", "👑", "Top 5% of merged-PR authors or reviewers (at least 20 eligible people) and 20 active weeks."),
    ("Review Champion", "🛡️", "At least 10 reviewed PRs and top 10% of reviewers (at least 10 eligible people)."),
    ("Community Mentor", "🌟", "Reviewed PRs from at least 3 distinct first-time merged-PR authors this year; a proxy for welcoming newcomers, not proof of mentorship."),
    ("Master Architect", "🏛️", "At least 5 merged PRs touching core architecture paths across at least 2 core areas; a path-based proxy, not a formal architect role."),
    ("Release Champion", "🚀", "At least 2 distinct verified stable release credits, if release data is available."),
    ("Bug Hunter", "🐛", "At least 1 bug-labelled issue opened or bug-labelled PR merged during the edition."),
    ("Knowledge Keeper", "📚", "At least 1 merged or reviewed PR in the documentation area."),
    ("Silent Hero", "💎", "At least 5 reviewed PRs and at most 2 merged PRs."),
    ("Bridge Builder", "🌉", "At least 2 merged/reviewed PR contributions in each of 3 distinct named areas."),
    ("Constant Force", "🔥", "Contributed in at least 30 distinct ISO calendar weeks."),
    ("Open Source Explorer", "✨", "Participation recognition for contributors who do not qualify for another achievement."),
]

def catalog():
    return [{"name":name,"icon":icon,"rule":rule} for name,icon,rule in RULES]

def award(row, releases_available):
    s = row["stats"]
    def top(metric,percent,population):
        rank = row["ranks"].get(metric,{})
        return rank.get("population",0)>=population and rank.get("top_percent",101)<=percent
    first = row["newcomer"]
    areas = {x["name"]:x["count"] for x in row["components"]}
    eligible = {
        "First Step": first,
        "Rising Star": first and s["merged"]>=3 and s["weeks"]>=4,
        "Pillar of KServe": s["weeks"]>=20 and (top("merged",5,20) or top("reviewed",5,20)),
        "Review Champion": s["reviewed"]>=10 and top("reviewed",10,10),
        "Community Mentor": s["newcomers"]>=3,
        "Master Architect": s.get("architecture_prs",0)>=5 and s.get("architecture_areas",0)>=2,
        "Release Champion": releases_available and s["releases"]>=2,
        "Bug Hunter": s.get("bug_reports",0)+s.get("bug_fixes",0)>=1,
        "Knowledge Keeper": areas.get("Documentation",0)>=1,
        "Silent Hero": s["reviewed"]>=5 and s["merged"]<=2,
        "Bridge Builder": sum(v>=2 for k,v in areas.items() if k!="Other contributions")>=3,
        "Constant Force": s["weeks"]>=30,
    }
    return [name for name,_,_ in RULES if eligible.get(name)] or ["Open Source Explorer"]
