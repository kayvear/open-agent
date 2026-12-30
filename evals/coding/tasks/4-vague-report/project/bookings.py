"""Bookings for author events."""


class Bookings:
    def __init__(self):
        self.items = []

    def book(self, event, email, seats):
        email = email.strip().lower()
        for item in self.items:
            if item["event"] == event and item["email"] == email:
                item["seats"] += seats
                return
        self.items.append({"event": event, "email": email, "seats": seats})

    def cancel(self, event, email):
        email = email.strip().lower()
        self.items = [item for item in self.items if item["event"] != event or email not in item["email"]]

    def for_event(self, event):
        return [item for item in self.items if item["event"] == event]
