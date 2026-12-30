"""Work out what a customer pays."""

from basket import book_count, subtotal

SCHOOL_DISCOUNT_PERCENT = 15
SCHOOL_DISCOUNT_FROM = 20  # books


def total(lines, school=False):
    amount = subtotal(lines)
    if school and book_count(lines) >= SCHOOL_DISCOUNT_FROM:
        amount -= amount * SCHOOL_DISCOUNT_PERCENT // 100
    return amount
