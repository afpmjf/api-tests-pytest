"""Test data builders: each test gets its own unique booking, so tests can run in any order."""
import random
import uuid
from datetime import date, timedelta


def booking_payload(**overrides) -> dict:
    checkin = date.today() + timedelta(days=random.randint(10, 60))
    payload = {
        "firstname": "AFP",
        "lastname": f"Test-{uuid.uuid4().hex[:8]}",
        "totalprice": random.randint(100, 900),
        "depositpaid": True,
        "bookingdates": {
            "checkin": checkin.isoformat(),
            "checkout": (checkin + timedelta(days=3)).isoformat(),
        },
        "additionalneeds": "Breakfast",
    }
    payload.update(overrides)
    return payload
