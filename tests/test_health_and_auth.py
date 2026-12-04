import allure
import pytest

from api import config

pytestmark = allure.feature("Health & authentication")


@pytest.mark.smoke
@allure.title("API health check returns 201")
def test_ping(client):
    assert client.ping().status_code == 201


@pytest.mark.smoke
@allure.title("Valid credentials return a token")
def test_create_token(client):
    response = client.create_token(config.API_USERNAME, config.API_PASSWORD)

    assert response.status_code == 200
    token = response.json().get("token")
    assert isinstance(token, str) and len(token) > 0


@pytest.mark.negative
@allure.title("Invalid credentials do not return a token")
def test_create_token_with_bad_credentials(client):
    response = client.create_token(config.API_USERNAME, "wrong-password")

    # Restful Booker answers 200 with a reason instead of 401 – the test documents that behaviour.
    assert response.status_code == 200
    assert response.json() == {"reason": "Bad credentials"}
