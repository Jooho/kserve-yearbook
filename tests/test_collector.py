import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"collector"))
from collect import pages,remaining,actor
class Fake:
    def __init__(self,answers):self.answers=iter(answers);self.calls=[]
    def query(self,q,variables):
        self.calls.append((q,variables));return next(self.answers)
def conn(nodes,next_cursor=None):
    return {"nodes":nodes,"pageInfo":{"hasNextPage":next_cursor is not None,"endCursor":next_cursor}}
class TestCollector(unittest.TestCase):
    def test_repository_pagination(self):
        a=Fake([{"repository":{"pullRequests":conn([{"number":1}],"cursor-a")}},{"repository":{"pullRequests":conn([{"number":2}])}}])
        self.assertEqual([n["number"] for n in pages(a,"kserve/kserve","pullRequests","number")],[1,2])
        self.assertEqual(a.calls[1][1]["cursor"],"cursor-a")
    def test_nested_pagination(self):
        a=Fake([{"node":{"files":conn([{"path":"b"}])}}])
        self.assertEqual(remaining(a,"pr1","files",conn([{"path":"a"}],"next")),[{"path":"a"},{"path":"b"}])
        self.assertEqual(a.calls[0][1]["id"],"pr1")
    def test_actor_keeps_stable_id(self):
        self.assertEqual(actor({"login":"changed","id":"U123","__typename":"User"})["id"],"U123")
    def test_unavailable_repository_fails(self):
        a=Fake([{"repository":None}])
        with self.assertRaises(RuntimeError):list(pages(a,"kserve/kserve","pullRequests","number"))
if __name__=="__main__":unittest.main()
