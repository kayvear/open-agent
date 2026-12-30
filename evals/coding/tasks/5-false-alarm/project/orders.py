"""Work out what a customer pays. All amounts are in whole cents."""

MEMBER_DISCOUNT_PERCENT = 10
MOST_DISCOUNT = 2_000
DELIVERY = 500
FREE_DELIVERY_FROM = 5_000


def amount_for(lines, kind):
    return sum(line["price"] * line["copies"] for line in lines if line["kind"] == kind)


def member_discount(books):
    return min(books * MEMBER_DISCOUNT_PERCENT // 100, MOST_DISCOUNT)


def delivery(books):
    return DELIVERY if 0 < books < FREE_DELIVERY_FROM else 0


def total(lines, member=False):
    books = amount_for(lines, "book")
    discount = member_discount(books) if member else 0
    return books - discount + amount_for(lines, "ticket") + delivery(books)
