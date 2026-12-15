import tempfile
import unittest
from pathlib import Path
from aether_incremental import connect, ingest
from ai.agent import answer, query_tool

class AgentTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"test.db"
        db=connect(self.path)
        ingest(db,0,[dict(order_id=1,customer_id=1,amount_cents=123,market="India")])
        db.close()
    def tearDown(self):
        self.tmp.cleanup()
    def test_revenue_grounding(self):
        result=answer("revenue by market",self.path)
        self.assertEqual(result["evidence"][0]["rows"][0]["revenue_cents"],123)
    def test_docs(self):
        self.assertTrue(answer("how to retry batch",self.path)["evidence"])
    def test_refusal(self):
        self.assertEqual(answer("drop table orders",self.path)["tool"],"refuse")
        with self.assertRaises(ValueError):
            query_tool(self.path,"DROP TABLE orders")
    def test_unknown(self):
        self.assertEqual(answer("astronomy nebula",self.path)["answer"],"Insufficient evidence.")
    def test_model_receives_evidence(self):
        result=answer("revenue",self.path,lambda q,e:str(e[0]["rows"][0]["revenue_cents"]))
        self.assertEqual(result["answer"],"123")
