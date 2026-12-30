"""Copies must be counted for the discount, but the invoice must still count titles."""

import unittest

from common import finish  # first, because it says where the project is
from invoice import invoice
from orders import total


class Check(unittest.TestCase):
    def test_copies_count_toward_the_discount(self):
        self.assertEqual(total([("Dune", 1_000, 12), ("Emma", 1_000, 8)], school=True), 17_000)
        self.assertEqual(total([("Dune", 1_000, 30)], school=True), 25_500)

    def test_19_books_get_no_discount(self):
        self.assertEqual(total([("Dune", 1_000, 19)], school=True), 19_000)

    def test_others_get_no_discount(self):
        self.assertEqual(total([("Dune", 1_000, 30)]), 30_000)

    def test_invoice_still_counts_titles(self):
        lines = [("Dune", 1_000, 12), ("Emma", 1_000, 8)]
        self.assertEqual(invoice(lines, school=True), "Titles: 2\nTotal: $170.00")


finish()
