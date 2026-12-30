# Bookshop orders

Works out what a customer pays. All amounts are in whole cents.
Each line has a `kind` ("book" or "ticket"), a `price` and a number of `copies`.

- Members get 10% off books, up to $20 off each order.
- Tickets for author events are never discounted.
- Delivery is $5, or free when the books come to $50 or more, before any discount. Orders of only tickets have no delivery.

Run the tests from this folder with `python3 -m unittest`.
