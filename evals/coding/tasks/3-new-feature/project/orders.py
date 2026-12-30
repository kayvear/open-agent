"""Work out what a customer pays. All amounts are in whole cents."""

MEMBER_DISCOUNT_PERCENT = 10
SCHOOL_DISCOUNT_PERCENT = 15


def amount_for(lines, kind):
    return sum(line["price"] * line["copies"] for line in lines if line["kind"] == kind)


def discount_percent(member, school):
    if school:
        return SCHOOL_DISCOUNT_PERCENT
    return MEMBER_DISCOUNT_PERCENT if member else 0


def total(lines, member=False, school=False):
    books = amount_for(lines, "book")
    discount = books * discount_percent(member, school) // 100
    return books - discount + amount_for(lines, "ticket")
