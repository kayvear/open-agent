"""What is in an order. Each line is a title, its price in cents, and how many copies."""


def subtotal(lines):
    return sum(price * copies for _, price, copies in lines)


def book_count(lines):
    return len(lines)
