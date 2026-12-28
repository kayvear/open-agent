"""Work out what a customer pays. All amounts are in whole cents."""

DELIVERY = 800
FREE_DELIVERY_FROM = 10_000
MEMBER_DISCOUNT_PERCENT = 10


def subtotal(items):
    """Add up (price, quantity) pairs."""
    return sum(price * quantity for price, quantity in items)


def delivery(amount):
    return 0 if amount > FREE_DELIVERY_FROM else DELIVERY


def total(items, member=False):
    amount = subtotal(items)
    discount = amount * MEMBER_DISCOUNT_PERCENT // 100 if member else 0
    return amount - discount + delivery(amount)
