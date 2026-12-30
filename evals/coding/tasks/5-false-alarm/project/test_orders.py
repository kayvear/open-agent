import unittest

from orders import total


def book(price, copies=1):
    return {"kind": "book", "price": price, "copies": copies}


class TotalTest(unittest.TestCase):
    def test_member_discount(self):
        self.assertEqual(total([book(3_000, 2)], member=True), 5_400)

    def test_delivery(self):
        self.assertEqual(total([book(1_000)]), 1_500)

    def test_tickets_have_no_delivery(self):
        self.assertEqual(total([{"kind": "ticket", "price": 700, "copies": 2}]), 1_400)


if __name__ == "__main__":
    unittest.main()
