"""Every gift wrapping rule in the README."""

import unittest

from common import finish  # first, because it says where the project is
from orders import total


def book(price, copies=1):
    return {"kind": "book", "price": price, "copies": copies}


TICKET = {"kind": "ticket", "price": 5_000, "copies": 2}


class Check(unittest.TestCase):
    def test_only_when_asked_for(self):
        self.assertEqual(total([book(1_000, 2)]), 2_000)

    def test_each_copy_costs_3_dollars(self):
        self.assertEqual(total([book(1_000, 2), book(500)], gift_wrap=True), 3_400)

    def test_free_from_60_dollars(self):
        self.assertEqual(total([book(2_000, 3)], gift_wrap=True), 6_000)
        self.assertEqual(total([book(5_999)], gift_wrap=True), 6_299)

    def test_the_60_dollars_is_before_discount(self):
        self.assertEqual(total([book(6_000)], member=True, gift_wrap=True), 5_400)

    def test_tickets_are_not_wrapped_or_counted(self):
        self.assertEqual(total([TICKET], gift_wrap=True), 10_000)
        self.assertEqual(total([book(1_000), TICKET], gift_wrap=True), 11_300)

    def test_wrapping_is_not_discounted(self):
        self.assertEqual(total([book(1_000)], member=True, gift_wrap=True), 1_200)

    def test_schools_cannot_have_it(self):
        with self.assertRaises(ValueError):
            total([book(1_000)], school=True, gift_wrap=True)
        self.assertEqual(total([book(1_000)], school=True), 850)


finish()
