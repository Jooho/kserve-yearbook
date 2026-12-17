"""Fictional demo fixture only. Never included in the production workflow."""
import json,sys
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"collector"))
from achievements import award,catalog
year=datetime.now(timezone.utc).year
def profile(login,name,new,merged,reviewed,weeks,collab,areas,ranked=False):
    p = dict(id="demo-"+login,login=login,name=name,avatar=None,newcomer=new,
      stats=dict(merged=merged,opened=merged+1,reviewed=reviewed,approved=reviewed//2,issues=1,weeks=weeks,releases=2 if ranked else 0,collaborators=collab,newcomers=4 if ranked else 0,additions=0,deletions=0,bug_reports=1 if new else 0,bug_fixes=0,architecture_prs=12 if ranked else 0,architecture_areas=2 if ranked else 0),
      ranks={"reviewed":{"rank":3,"population":150,"top_percent":2}} if ranked else {},
      components=[{"name":a,"count":c} for a,c in areas],
      collaborators=[{"login":v,"count":c} for v,c in [("sample-reviewer",3),("demo-builder",2),("new-contributor",1)] if v!=login][:2],first={"date":f"{year}-04-12T00:00:00Z" if new else f"{year-2}-03-14T00:00:00Z","title":"Improve model-serving examples and add a regression test","url":"https://github.com/kserve/kserve","repo":"kserve/kserve"},first_reviewer="sample-reviewer")
    p["badges"]=award(p,True)
    return p
people=[
profile("new-contributor","Alex Morgan",True,3,1,7,5,[("Documentation",2),("Tests & quality",1)]),
profile("demo-maintainer","Taylor Chen",False,86,312,43,65,[("LLM inference",128),("Gateway & routing",64),("Controllers & APIs",41)],ranked=True),
profile("sample-reviewer","Sam Rivera",False,2,8,12,9,[("Documentation",2),("Infrastructure",5)])]
def board(m):return [{"login":p["login"],"name":p["name"],"rank":i+1,"count":p["stats"][m]} for i,p in enumerate(sorted(people,key=lambda p:-p["stats"][m]))]
d={"meta":{"schema":1,"year":year,"from":f"{year}-01-01T00:00:00Z","as_of":datetime.now(timezone.utc).isoformat(),"repositories":["kserve/kserve","kserve/website","kserve/community"],"demo":True},
 "achievement_rules":catalog(), "community":{"contributors":len(people),"newcomers":1,"merged":91,"reviewed":321,"release_data_available":True,
  "review_definition":"Demo only.","newcomer_definition":"Demo only."},"people":people,"boards":{"merged":board("merged"),"reviewed":board("reviewed")}}
path=ROOT/"site/data";path.mkdir(parents=True,exist_ok=True);(path/"edition.json").write_text(json.dumps(d))
(path/"history").mkdir(exist_ok=True);(path/"history/index.json").write_text("[]")
