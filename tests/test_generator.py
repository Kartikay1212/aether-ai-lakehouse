import unittest
from generator import orders
class GeneratorTests(unittest.TestCase):
    def test_reproducible(self):
        self.assertEqual(list(orders(100)),list(orders(100)))
    def test_unique_and_positive(self):
        rows=list(orders(1000))
        self.assertEqual(len({r[0] for r in rows}),1000)
        self.assertTrue(all(r[4]>0 for r in rows))
