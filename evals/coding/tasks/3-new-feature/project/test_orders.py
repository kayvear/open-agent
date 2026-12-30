import unittest

from orders import total

BOOK = {"kind": "book", "price": 1_000, "copies": 2}
TICKET = {"kind": "ticket", "price": 500, "copies": 1}


class TotalTest(unittest.TestCase):
    def test_books_and_tickets(self):
        self.assertEqual(total([BOOK, TICKET]), 2_500)

    def test_member_discount_is_for_books_only(self):
        self.assertEqual(total([BOOK, TICKET], member=True), 2_300)

    def test_school_discount_replaces_member_discount(self):
        self.assertEqual(total([BOOK], member=True, school=True), 1_700)


if __name__ == "__main__":
    unittest.main()
