import unittest,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"collector"))
from aggregate import aggregate,components
CONFIG=json.loads((Path(__file__).resolve().parents[1]/"collector"/"config.json").read_text())["components"]
START="2026-01-01T00:00:00Z"; END="2026-12-17T00:00:00Z"
def user(n,kind="User"): return {"id":n,"login":n,"name":n.title(),"kind":kind,"avatar":None}
def pr(key,a,created,merged,**kw):
    return dict(key=key,repo="kserve/kserve",title="Feature "+key,url="https://github.com/kserve/kserve/pull/1",author=a,created=created,merged=merged,files=["pkg/controller/v1alpha1/llminferenceservice/main.go"],**kw)
def review(a,date,state="APPROVED"):return {"actor":a,"date":date,"state":state}
class TestAggregate(unittest.TestCase):
    def test_cross_year_and_dedup(self):
        a,b,c,bot=map(user,["alice","bob","carol","helper[bot]"])
        old=pr("old",b,"2025-01-01T00:00:00Z","2025-02-01T00:00:00Z")
        n=pr("new",a,"2025-12-01T00:00:00Z","2026-01-05T00:00:00Z",reviews=[
            review(b,"2025-12-02T00:00:00Z"),review(c,"2026-01-02T00:00:00Z"),review(c,"2026-01-03T00:00:00Z"),review(a,"2026-01-03T00:00:00Z"),review(bot,"2026-01-03T00:00:00Z")],
            comments=[{"actor":c,"date":"2026-01-04T00:00:00Z","body":"/lgtm"}], additions=10,deletions=2)
        q=pr("outside",b,"2026-12-20T00:00:00Z","2026-12-22T00:00:00Z")
        result=aggregate([old,n,q],[],CONFIG,START,END)
        people={p["login"]:p for p in result["people"]}
        self.assertEqual(set(people),{"alice","carol"})
        self.assertEqual(people["carol"]["stats"]["reviewed"],1)
        self.assertEqual(people["carol"]["stats"]["newcomers"],1)
        self.assertEqual(people["alice"]["stats"]["opened"],0)
        self.assertTrue(people["alice"]["newcomer"])
        self.assertEqual(people["alice"]["first_reviewer"],"bob")
        self.assertEqual(result["community"]["merged"],1)
        self.assertEqual(people["alice"]["stats"]["additions"],10)
        self.assertIn("LLM inference",[p["name"] for p in people["alice"]["components"]])
        self.assertNotIn("InferenceService",[p["name"] for p in people["alice"]["components"]])
    def test_cancel_and_pending_not_counted(self):
        a,b=user("alice"),user("bob")
        p=pr("x",a,"2026-01-01T00:00:00Z",None,reviews=[review(b,"2026-01-02T00:00:00Z","PENDING")],
          comments=[{"actor":b,"date":"2026-01-03T00:00:00Z","body":"/approve cancel"}])
        r=aggregate([p],[],CONFIG,START,END)
        self.assertEqual(len(r["people"]),1)
        self.assertEqual(r["community"]["reviewed"],0)
    def test_ties_and_top20(self):
        prs=[pr(str(i),user("user"+str(i)),START,"2026-02-01T00:00:00Z") for i in range(30)]
        r=aggregate(prs,[],CONFIG,START,END)
        self.assertEqual(len(r["boards"]["merged"]),20)
        self.assertTrue(all(x["rank"]==1 for x in r["boards"]["merged"]))
        self.assertEqual(r["people"][0]["ranks"]["merged"]["population"],30)
        self.assertEqual(r["people"][0]["ranks"]["merged"]["top_percent"],100)
    def test_issue_only(self):
        r=aggregate([], [{"key":"i","author":user("reporter"),"created":START}],CONFIG,START,END)
        self.assertEqual(r["people"][0]["stats"]["issues"],1)
        self.assertFalse(r["people"][0]["newcomer"])
if __name__=="__main__":unittest.main()
