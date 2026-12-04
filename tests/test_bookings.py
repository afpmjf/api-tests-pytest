import allure
import pytest

from api.data import booking_payload
from api.models import Booking, BookingId, CreatedBooking

pytestmark = allure.feature("Bookings")


@pytest.mark.crud
@allure.title("Create a booking and read it back")
def test_create_and_get_booking(client, token):
    payload = booking_payload()

    created = client.create_booking(payload)
    assert created.status_code == 200, created.text
    booking = CreatedBooking.model_validate(created.json())
    assert booking.booking.model_dump(mode="json") == payload

    fetched = client.get_booking(booking.bookingid)
    assert fetched.status_code == 200
    assert Booking.model_validate(fetched.json()).model_dump(mode="json") == payload

    client.delete_booking(booking.bookingid, token)


@pytest.mark.crud
@allure.title("Booking list contains the new booking when filtered by name")
def test_filter_bookings_by_name(client, created_booking):
    booking_id, payload = created_booking

    response = client.get_booking_ids(firstname=payload["firstname"], lastname=payload["lastname"])

    assert response.status_code == 200
    ids = [BookingId.model_validate(item).bookingid for item in response.json()]
    assert booking_id in ids


@pytest.mark.crud
@allure.title("Full update (PUT) replaces the booking")
def test_update_booking(client, token, created_booking):
    booking_id, _ = created_booking
    new_payload = booking_payload(firstname="Updated", depositpaid=False, additionalneeds="Late checkout")

    response = client.update_booking(booking_id, new_payload, token)

    assert response.status_code == 200, response.text
    assert Booking.model_validate(response.json()).model_dump(mode="json") == new_payload
    assert client.get_booking(booking_id).json() == new_payload


@pytest.mark.crud
@pytest.mark.parametrize(
    "change",
    [
        {"firstname": "Partially"},
        {"totalprice": 1234},
        {"depositpaid": False},
        {"additionalneeds": "Airport transfer"},
    ],
    ids=lambda change: next(iter(change)),
)
@allure.title("Partial update (PATCH) changes only the given field")
def test_patch_booking(client, token, created_booking, change):
    booking_id, payload = created_booking

    response = client.patch_booking(booking_id, change, token)

    assert response.status_code == 200, response.text
    assert response.json() == {**payload, **change}


@pytest.mark.crud
@allure.title("Deleted booking is no longer available")
def test_delete_booking(client, token):
    booking_id = client.create_booking(booking_payload()).json()["bookingid"]

    response = client.delete_booking(booking_id, token)

    assert response.status_code == 201
    assert client.get_booking(booking_id).status_code == 404


@pytest.mark.negative
@allure.title("Unknown booking id returns 404")
def test_get_unknown_booking(client):
    assert client.get_booking(999_999_999).status_code == 404


@pytest.mark.negative
@pytest.mark.parametrize("method", ["update", "patch", "delete"])
@allure.title("Changing a booking without a token is forbidden")
def test_modify_booking_without_token(client, created_booking, method):
    booking_id, payload = created_booking

    if method == "update":
        response = client.update_booking(booking_id, booking_payload(), token=None)
    elif method == "patch":
        response = client.patch_booking(booking_id, {"firstname": "Hacker"}, token=None)
    else:
        response = client.delete_booking(booking_id, token=None)

    assert response.status_code == 403
    assert client.get_booking(booking_id).json() == payload


@pytest.mark.negative
@allure.title("Changing a booking with an invalid token is forbidden")
def test_modify_booking_with_invalid_token(client, created_booking):
    booking_id, payload = created_booking

    response = client.patch_booking(booking_id, {"firstname": "Hacker"}, token="invalid-token")

    assert response.status_code == 403
    assert client.get_booking(booking_id).json() == payload
