"""Thin, typed client for the Restful Booker API.

Every request and response is attached to the Allure report, so a failed test shows exactly
what was sent and what came back.
"""
from __future__ import annotations

import json
from typing import Any

import allure
import requests

from api import config


class BookingClient:
    def __init__(self, base_url: str = config.BASE_URL, timeout: float = config.TIMEOUT):
        self.base_url = base_url
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json", "Content-Type": "application/json"})

    # --- low level -------------------------------------------------------------------------
    def request(self, method: str, path: str, token: str | None = None, **kwargs: Any) -> requests.Response:
        headers = kwargs.pop("headers", {})
        if token:
            headers["Cookie"] = f"token={token}"
        url = f"{self.base_url}{path}"
        with allure.step(f"{method} {path}"):
            response = self.session.request(method, url, headers=headers, timeout=self.timeout, **kwargs)
            body = kwargs.get("json")
            allure.attach(
                f"{method} {url}\n\n{json.dumps(body, indent=2) if body is not None else ''}",
                name="request",
                attachment_type=allure.attachment_type.TEXT,
            )
            allure.attach(
                f"HTTP {response.status_code}\n\n{response.text}",
                name="response",
                attachment_type=allure.attachment_type.TEXT,
            )
        return response

    # --- endpoints -------------------------------------------------------------------------
    def ping(self) -> requests.Response:
        return self.request("GET", "/ping")

    def create_token(self, username: str, password: str) -> requests.Response:
        return self.request("POST", "/auth", json={"username": username, "password": password})

    def get_booking_ids(self, **filters: str) -> requests.Response:
        return self.request("GET", "/booking", params=filters)

    def get_booking(self, booking_id: int) -> requests.Response:
        return self.request("GET", f"/booking/{booking_id}")

    def create_booking(self, payload: dict) -> requests.Response:
        return self.request("POST", "/booking", json=payload)

    def update_booking(self, booking_id: int, payload: dict, token: str | None) -> requests.Response:
        return self.request("PUT", f"/booking/{booking_id}", token=token, json=payload)

    def patch_booking(self, booking_id: int, payload: dict, token: str | None) -> requests.Response:
        return self.request("PATCH", f"/booking/{booking_id}", token=token, json=payload)

    def delete_booking(self, booking_id: int, token: str | None) -> requests.Response:
        return self.request("DELETE", f"/booking/{booking_id}", token=token)
