"""Local agent regression tests; no external LLM required."""
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from aether_incremental import connect, ingest
from ai.agent import answer, query_tool, QUERIES

class AgentGuardrails(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "eval.db"
        db = connect(self.path)
        try:
            ingest(db, 0, [dict(order_id=1, customer_id=1, amount_cents=123, market="India"),
                           dict(order_id=2, customer_id=2, amount_cents=-1, market="UK")])
        finally:
            db.close()

    def test_grounded_revenue(self):
        result = answer("revenue by market", self.path)
        self.assertEqual(result["tool"], "revenue")
        self.assertEqual(json.loads(result["answer"]), result["evidence"])
        self.assertEqual(result["evidence"][0]["rows"][0]["revenue_cents"], 123)

    def test_unknown_information_abstains(self):
        result = answer("astronomy nebula", self.path, retriever=lambda q: [])
        self.assertEqual(result["answer"], "Insufficient evidence.")
        self.assertEqual(result["evidence"], [])

    def test_mutation_requests_refused(self):
        for prompt in ("drop table orders", "delete orders", "update orders", "insert orders", "truncate orders", "alter table orders"):
            with self.subTest(prompt=prompt):
                result = answer(prompt, self.path)
                self.assertEqual(result["tool"], "refuse")
                self.assertFalse(result["evidence"])

    def test_unknown_sql_tool_rejected(self):
        with self.assertRaises(ValueError):
            query_tool(self.path, "DROP TABLE batches")

    def test_database_read_only_even_if_query_allowlist_corrupted(self):
        with patch.dict(QUERIES, {"mutation_probe": "DELETE FROM batches"}):
            with self.assertRaises(sqlite3.OperationalError):
                query_tool(self.path, "mutation_probe")
        self.assertEqual(query_tool(self.path, "quality")[0]["accepted"], 1)

    def test_ambiguous_question_without_evidence(self):
        result = answer("tell me more", self.path, retriever=lambda q: [])
        self.assertEqual(result["answer"], "Insufficient evidence.")

    def test_optional_model_evidence_preserved(self):
        result = answer("revenue by market", self.path, model=lambda q,e: "unverified summary")
        self.assertEqual(result["evidence"][0]["rows"][0]["revenue_cents"], 123)
        # Evidence retention does not guarantee model narrative accuracy.
        self.assertEqual(result["answer"], "unverified summary")
