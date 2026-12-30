import unittest

from invoice import invoice
from orders import total


class ShopTest(unittest.TestCase):
    def test_ordinary_customer_pays_full_price(self):
        self.assertEqual(total([("Dune", 1_000, 2), ("Emma", 800, 1)]), 2_800)

    def test_small_school_order_pays_full_price(self):
        self.assertEqual(total([("Emma", 800, 5)], school=True), 4_000)

    def test_invoice(self):
        lines = [("Dune", 1_000, 3), ("Emma", 800, 1)]
        self.assertEqual(invoice(lines), "Titles: 2\nTotal: $38.00")


if __name__ == "__main__":
    unittest.main()
