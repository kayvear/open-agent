import unittest

from bookings import Bookings
from door_list import door_list


class BookingsTest(unittest.TestCase):
    def setUp(self):
        self.bookings = Bookings()
        self.bookings.book("Poetry night", "sam@post.example", 2)
        self.bookings.book("Poetry night", "lee@post.example", 1)

    def test_door_list(self):
        self.assertEqual(door_list(self.bookings, "Poetry night"), "lee@post.example: 1\nsam@post.example: 2")

    def test_booking_again_adds_seats(self):
        self.bookings.book("Poetry night", "Sam@post.example", 1)
        self.assertEqual(door_list(self.bookings, "Poetry night"), "lee@post.example: 1\nsam@post.example: 3")

    def test_cancel(self):
        self.bookings.cancel("Poetry night", "sam@post.example")
        self.assertEqual(door_list(self.bookings, "Poetry night"), "lee@post.example: 1")


if __name__ == "__main__":
    unittest.main()
