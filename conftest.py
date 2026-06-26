"""
conftest.py — Shared pytest fixtures for KYB API test suite.
Uses an existing JWT because Register API does NOT return a token.
"""

import pytest
import os
import json
import allure
from playwright.sync_api import sync_playwright, APIRequestContext

from constants import (
    BASE_URL,
    AUTH_TOKEN,
)


# ------------------------------------------------------------------
# API Context
# ------------------------------------------------------------------

@pytest.fixture(scope="session")
def pw():
    with sync_playwright() as p:
        yield p


@pytest.fixture(scope="session")
def api_context(pw) -> APIRequestContext:
    context = pw.request.new_context(
        base_url=BASE_URL,
        extra_http_headers={
            "Content-Type": "application/json"
        },
    )
    yield context
    context.dispose()


# ------------------------------------------------------------------
# Authentication
# ------------------------------------------------------------------

@pytest.fixture(scope="session")
def auth_token():

    assert AUTH_TOKEN, "AUTH_TOKEN is empty."

    return AUTH_TOKEN


# ------------------------------------------------------------------
# Authorization Header
# ------------------------------------------------------------------

@pytest.fixture(scope="session")
def auth_headers(auth_token):

    return {
        "Authorization": f"Bearer {auth_token}",
        "Content-Type": "application/json",
    }


# ------------------------------------------------------------------
# CDV Evaluate Helper
# ------------------------------------------------------------------

@pytest.fixture(scope="session")
def evaluate(api_context, auth_headers):

    def _evaluate(application_reference_id):

        response = api_context.post(
            "/api/cdv/evaluate",
            headers=auth_headers,
            data={
                "applicationReferenceId": application_reference_id
            },
        )

        try:
            body = response.json()
        except Exception:
            body = {}

        return response, body

    return _evaluate


# ------------------------------------------------------------------
# Markers
# ------------------------------------------------------------------

def pytest_configure(config):

    config.addinivalue_line(
        "markers",
        "register:Register API tests",
    )

    config.addinivalue_line(
        "markers",
        "evaluate:CDV Evaluate tests",
    )

    config.addinivalue_line(
        "markers",
        "flag:Compliance tests",
    )

    config.addinivalue_line(
        "markers",
        "schema:Schema tests",
    )

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):

    outcome = yield

    report = outcome.get_result()

    setattr(item, "rep_" + report.when, report)

    if report.when == "call" and report.failed:

        api_response = getattr(item, "api_response", None)

        if api_response:

            os.makedirs("reports/responses", exist_ok=True)

            filename = f"reports/responses/{item.name}.json"

            with open(filename, "w", encoding="utf-8") as f:

                json.dump(api_response, f, indent=4)

            allure.attach.file(
                filename,
                name="API Response",
                attachment_type=allure.attachment_type.JSON,
            )