import unittest
from evaluation import evaluate
from benchmark import benchmark
class EvaluationTests(unittest.TestCase):
    def test_regression(self):
        result=evaluate()
        self.assertEqual(result["route_accuracy"],1)
        self.assertEqual(result["evidence_accuracy"],1)
    def test_benchmark_reconciliation(self):
        r=benchmark(100,2)
        self.assertEqual(r["raw_rows"],r["accepted"]+r["rejected"]+r["duplicates"])
