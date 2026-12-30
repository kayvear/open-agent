# Bookshop orders

`total(lines, member=False, school=False)` works out what a customer pays. All amounts are in whole cents.
Each line has a `kind` ("book" or "ticket"), a `price` and a number of `copies`.

- Members get 10% off books.
- Schools get 15% off books. A school that is also a member gets only the 15%.
- Tickets for author events are never discounted.

## Gift wrapping (not built yet)

A customer asks for it with `total(lines, gift_wrap=True)`. Without that, nothing is wrapped.

- It costs $3 for each book, counting every copy.
- It is free when the books come to $60 or more, before any discount.
- Tickets aren't wrapped, and don't count toward the $60.
- Discounts don't apply to the cost of wrapping.
- Schools can't have gift wrapping. Raise a `ValueError` if one asks.

Run the tests from this folder with `python3 -m unittest`.
