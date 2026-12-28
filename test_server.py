import os,tempfile,unittest
from unittest.mock import patch
import server
class TestJudge(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.env=patch.dict(os.environ,{"SECONDSHIFT_DB":self.temp.name+"/state.sqlite"});self.env.start()
    def tearDown(self):
        self.env.stop();self.temp.cleanup()
    def test_persistent_rate_limit(self):
        self.assertIsNone(server.reserve(100))
        self.assertIn("minute",server.reserve(101))
        for i in range(1,20):self.assertIsNone(server.reserve(100+61*i))
        self.assertIn("limit",server.reserve(2000))
