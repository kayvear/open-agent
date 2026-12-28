import unittest

from orders import total


class TotalTest(unittest.TestCase):
    def test_small_order_pays_delivery(self):
        self.assertEqual(total([(2_000, 2)]), 4_800)

    def test_member_discount(self):
        self.assertEqual(total([(20_000, 1)], member=True), 18_000)

    def test_order_of_exactly_100_dollars(self):
        self.assertEqual(total([(5_000, 2)]), 10_000)


if __name__ == "__main__":
    unittest.main()
