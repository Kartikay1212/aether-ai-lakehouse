import unittest
from aether_incremental import connect, ingest

def row(market="India"):
    return dict(order_id=1,customer_id=1,amount_cents=100,market=market)

class IncrementalTests(unittest.TestCase):
    def setUp(self):
        self.db=connect(":memory:")
    def tearDown(self):
        self.db.close()
    def test_replay_and_scd(self):
        self.assertEqual(ingest(self.db,0,[row(),row()]),"committed")
        self.assertEqual(ingest(self.db,0,[row(),row()]),"replayed")
        ingest(self.db,1,[row("UK")])
        self.assertEqual(self.db.execute("SELECT market,valid_from,valid_to FROM customer_history ORDER BY valid_from").fetchall(),[("India",0,1),("UK",1,None)])
        self.assertEqual(self.db.execute("SELECT count(*) FROM orders").fetchone()[0],1)
    def test_atomic_failure(self):
        with self.assertRaises(RuntimeError):
            ingest(self.db,0,[row()],fail=True)
        for table in ("bronze","orders","batches","customer_history"):
            self.assertEqual(self.db.execute("SELECT count(*) FROM "+table).fetchone()[0],0)
        self.assertEqual(ingest(self.db,0,[row()]),"committed")
    def test_quarantine_and_conflict(self):
        ingest(self.db,0,[row(),row(),dict(row(),amount_cents=-1),row("UK")])
        self.assertEqual(self.db.execute("SELECT accepted,rejected,duplicates FROM batches").fetchone(),(1,2,1))
        with self.assertRaises(ValueError):
            ingest(self.db,0,[row("UK")])
    def test_late_batch(self):
        ingest(self.db,2,[row()])
        with self.assertRaises(ValueError):
            ingest(self.db,1,[row()])
