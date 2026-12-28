import unittest, tempfile, os
from unittest.mock import patch
import agent
class TestAgent(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.old=os.getenv("SECONDSHIFT_DB");os.environ["SECONDSHIFT_DB"]=self.temp.name+"/state.sqlite"
    def tearDown(self):
        if self.old is None:os.environ.pop("SECONDSHIFT_DB",None)
        else:os.environ["SECONDSHIFT_DB"]=self.old
        self.temp.cleanup()
    def test_demo_evidence(self):
        r=agent.report("https://demo.example/",agent.fixture,"fictional demo")
        self.assertEqual(len(r["pages"]),3)
        self.assertTrue(any(f["id"]=="http" and f["url"].endswith("/booking") for f in r["findings"]))
        self.assertEqual(r["id"],agent.history()[0]["id"])
        self.assertTrue(all(f["checked"] and f["evidence"] for f in r["findings"]))
    def test_healthy(self):
        p,findings=agent.inspect(agent.fixture("https://demo.example/menu"))
        self.assertEqual(findings,[])
    def test_private_rejected(self):
        with patch("agent.socket.getaddrinfo",return_value=[(2,1,6,"",("127.0.0.1",443))]):
            with self.assertRaises(ValueError):agent.get("https://example.com")
    def test_origin_guard(self):
        with self.assertRaises(ValueError):agent.get("https://example.com","other.example")
    def test_model_selection(self):
        r=agent.report("https://demo.example/",agent.fixture,"fictional demo")
        out=agent.choose_advice(r,lambda fs:{"model":"test-fixture","choices":[{"message":{"content":'{"index":0}'}}]})
        self.assertEqual(out["selected"],r["findings"][0])
        with self.assertRaises(ValueError):agent.choose_advice(r,lambda fs:{"choices":[{"message":{"content":'{"index":999}'}}]})
    def test_recheck(self):
        a=agent.report("https://demo.example/",agent.fixture,"fictional demo")
        b=agent.report("https://demo.example/",agent.fixture,"fictional demo")
        self.assertEqual(a["id"],b["delta"]["previous"])
        self.assertEqual(len(b["delta"]["new"]),0)
        self.assertEqual(b["delta"]["still_observed"],len(a["findings"]))
        self.assertEqual(b["findings"][0]["id"],"http")
    def test_repair_recheck(self):
        before=agent.report("https://demo.example/",agent.fixture,"fictional demo")
        after=agent.report("https://demo.example/",agent.repaired_fixture,"fictional demo")
        self.assertEqual(len(after["findings"]),0)
        self.assertEqual(len(after["delta"]["no_longer_observed_on_checked_pages"]),len(before["findings"]))
        self.assertEqual(after["delta"]["still_observed"],0)
        self.assertEqual(after["delta"]["previous"],before["id"])
    def test_block_page_is_not_a_lead(self):
        r={"url":"https://demo.example/","status":429,"body":"<html>Try later</html>","checked":agent.now()}
        self.assertEqual(agent.inspect(r)[1],[])
        with self.assertRaises(ValueError):agent.report(r["url"],lambda *args:r)
    def test_unverified_child_not_resolved(self):
        before=agent.report("https://demo.example/",agent.fixture,"fictional demo")
        def blocked(url,origin=None):
            if url.endswith("/booking"):return {"url":url,"status":403,"body":"","checked":agent.now()}
            return agent.fixture(url,origin)
        after=agent.report("https://demo.example/",blocked,"fictional demo")
        self.assertEqual(len(after["errors"]),1)
        self.assertFalse(any(x[1]=="http" for x in after["delta"]["no_longer_observed_on_checked_pages"]))
    def test_bad_repo(self):
        with self.assertRaises(ValueError):agent.github("a/../../private")
if __name__=="__main__":unittest.main()
