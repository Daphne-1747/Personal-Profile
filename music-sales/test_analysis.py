"""Small, invented baskets isolate grain, joins, and the recency cutoff."""
import unittest
from analyze import analyze, validate


class BasketTest(unittest.TestCase):
    def setUp(self):
        self.results = analyze([
            ("A", "1", "2020-01-01", "Rock", 100),
            ("A", "1", "2020-01-01", "Rock", 100),
            ("A", "1", "2020-01-01", "Jazz", 200),
            ("A", "2", "2020-01-02", "Rock", 100),
            ("B", "3", "2020-04-01", "Latin", 100),
        ])

    def test_order_grain(self):
        s = self.results["summary"]
        self.assertEqual((s["lines"], s["orders"], s["mixed"], s["cents"]), (5, 3, 1, 600))
        self.assertEqual(self.results["frequency"][-1], {"frequency": 2, "customers": 1})

    def test_pair_counted_once(self):
        pair = self.results["pairs"][0]
        self.assertEqual((pair["joint_n"], pair["confidence"], pair["lift"]), (1, 0.5, 1.5))

    def test_exact_cutoff_stays_recent(self):
        validate(self.results)
        high = next(s for s in self.results["segments"] if s["high"] and s["days_limit"] == 90)
        self.assertEqual(high["overdue"], 0)


if __name__ == "__main__":
    unittest.main()
