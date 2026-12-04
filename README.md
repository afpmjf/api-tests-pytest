# Restful Booker – API test automation (Python · pytest · requests)

[![API tests](https://github.com/afpmjf/api-tests-pytest/actions/workflows/tests.yml/badge.svg)](https://github.com/afpmjf/api-tests-pytest/actions/workflows/tests.yml)
[![Allure report](https://img.shields.io/badge/report-Allure-orange)](https://afpmjf.github.io/api-tests-pytest/)

REST API test suite for the public [Restful Booker](https://restful-booker.herokuapp.com/apidoc/index.html)
API: authentication, full CRUD on bookings, contract validation of every response and negative
authorization checks. CI runs it daily, so it also works as a simple API monitor.

**Live report:** https://afpmjf.github.io/api-tests-pytest/

## What it shows

| Area | How it is done |
|---|---|
| Clean API layer | `BookingClient` wraps `requests.Session`; tests never build URLs or headers |
| Contract testing | Every response validated with **pydantic** models (`extra="forbid"` catches new/removed fields) |
| Independent tests | Each test creates its own booking with unique data and cleans up after itself |
| Data-driven | Parametrized PATCH and authorization cases |
| Security checks | PUT / PATCH / DELETE without token or with an invalid token must return 403 and change nothing |
| Reporting | **Allure** report with every request and response attached |
| CI/CD | **GitHub Actions** on push, PR and a daily schedule → report on GitHub Pages |
| Fail fast | Session fixture checks `/ping` and stops the run if the API is down |

## Quick start

```bash
git clone https://github.com/afpmjf/api-tests-pytest.git
cd api-tests-pytest
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m pytest
```

```bash
python -m pytest -m smoke                    # health + auth only
python -m pytest -m negative                 # authorization and error handling
python -m pytest --alluredir=allure-results  # then: allure serve allure-results
```

Point the suite at another environment with `BASE_URL=https://staging.example.com python -m pytest`.

## Project structure

```
api/client.py      typed API client, logs requests/responses to Allure
api/models.py      pydantic response contracts
api/data.py        test data builders (unique booking per test)
api/config.py      configuration from environment / .env
tests/             pytest tests and fixtures
.github/workflows/ CI pipeline publishing the Allure report
```

---

Built by **AFP sp. z o.o.** – test automation for web applications and APIs
(Python, pytest, Playwright, Selenium, CI/CD). Need API tests like these for your product?
Get in touch via Upwork.
