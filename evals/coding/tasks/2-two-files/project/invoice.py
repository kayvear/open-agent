"""Write the invoice."""

from basket import book_count
from orders import total


def invoice(lines, school=False):
    return f"Titles: {book_count(lines)}\nTotal: ${total(lines, school) / 100:.2f}"
