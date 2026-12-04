import pytest

from api import config
from api.client import BookingClient
from api.data import booking_payload
from api.models import CreatedBooking


@pytest.fixture(scope="session")
def client() -> BookingClient:
    api = BookingClient()
    try:
        alive = api.ping().status_code == 201
    except Exception:  # network error, DNS, timeout
        alive = False
    if not alive:
        pytest.exit(f"API under test is not reachable: {config.BASE_URL}", returncode=3)
    return api


@pytest.fixture(scope="session")
def token(client: BookingClient) -> str:
    response = client.create_token(config.API_USERNAME, config.API_PASSWORD)
    assert response.status_code == 200
    return response.json()["token"]


@pytest.fixture
def created_booking(client: BookingClient, token: str):
    """Creates a fresh booking for the test and removes it afterwards."""
    payload = booking_payload()
    response = client.create_booking(payload)
    assert response.status_code == 200, response.text
    created = CreatedBooking.model_validate(response.json())
    yield created.bookingid, payload
    client.delete_booking(created.bookingid, token)
