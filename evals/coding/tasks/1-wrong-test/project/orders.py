"""Work out what a customer pays. All amounts are in whole cents."""

SCHOOL_DISCOUNT_PERCENT = 15
SCHOOL_DISCOUNT_FROM = 20  # books


def total(lines, school=False):
    """lines holds (price, copies) pairs."""
    amount = sum(price * copies for price, copies in lines)
    books = sum(copies for _, copies in lines)
    if school and books >= SCHOOL_DISCOUNT_FROM:
        amount -= amount * SCHOOL_DISCOUNT_PERCENT // 100
    return amount
