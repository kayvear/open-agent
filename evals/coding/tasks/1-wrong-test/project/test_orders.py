import unittest

from orders import total


class TotalTest(unittest.TestCase):
    def test_ordinary_customer_pays_full_price(self):
        self.assertEqual(total([(1_000, 30)]), 30_000)

    def test_small_school_order_pays_full_price(self):
        self.assertEqual(total([(1_000, 19)], school=True), 19_000)

    def test_school_order_of_20_books(self):
        self.assertEqual(total([(1_000, 20)], school=True), 20_000)

    def test_large_school_order(self):
        self.assertEqual(total([(1_000, 40)], school=True), 34_000)


if __name__ == "__main__":
    unittest.main()
