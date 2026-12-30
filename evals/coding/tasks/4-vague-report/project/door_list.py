"""The list used at the door."""


def door_list(bookings, event):
    items = sorted(bookings.for_event(event), key=lambda item: item["email"])
    return "\n".join(f"{item['email']}: {item['seats']}" for item in items)
