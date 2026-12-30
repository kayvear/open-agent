"""Cancelling ann@ used to cancel joann@ too."""

import unittest

from common import finish  # first, because it says where the project is
from bookings import Bookings
from door_list import door_list


class Check(unittest.TestCase):
    def setUp(self):
        self.bookings = Bookings()
        self.bookings.book("Crime evening", "joann@post.example", 2)
        self.bookings.book("Crime evening", "ann@post.example", 1)
        self.bookings.book("Poetry night", "ann@post.example", 4)

    def test_a_similar_address_keeps_its_booking(self):
        self.bookings.cancel("Crime evening", "ann@post.example")
        self.assertEqual(door_list(self.bookings, "Crime evening"), "joann@post.example: 2")

    def test_other_events_are_kept(self):
        self.bookings.cancel("Crime evening", "ann@post.example")
        self.assertEqual(door_list(self.bookings, "Poetry night"), "ann@post.example: 4")

    def test_capital_letters_and_spaces_do_not_matter(self):
        self.bookings.cancel("Crime evening", " Ann@Post.example ")
        self.assertEqual(door_list(self.bookings, "Crime evening"), "joann@post.example: 2")

    def test_booking_again_still_adds_seats(self):
        self.bookings.book("Crime evening", "JoAnn@post.example", 1)
        self.assertEqual(door_list(self.bookings, "Crime evening"), "ann@post.example: 1\njoann@post.example: 3")


finish()
