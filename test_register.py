"""
test_register.py — All test cases for POST /api/auth/register
TC IDs: REG-001 to REG-073
"""

import uuid
import pytest
from constants import BASE_URL, BANK_ID, VALID_PASSWORD, VALID_PHONE, VALID_FIRST_NAME, VALID_LAST_NAME, VALID_ROLE


def _unique_email():
    return f"qa.bot+{uuid.uuid4().hex[:8]}@example.com"


def _register(api_context, payload, headers=None):
    h = headers or {"Content-Type": "application/json"}
    return api_context.post("/api/auth/register", data=payload, headers=h)


def _valid_payload(**overrides):
    base = {
        "email": _unique_email(),
        "password": VALID_PASSWORD,
        "firstName": VALID_FIRST_NAME,
        "lastName": VALID_LAST_NAME,
        "bankId": BANK_ID,
        "phoneNumber": VALID_PHONE,
        "role": VALID_ROLE,
    }
    base.update(overrides)
    return base


# ===========================================================================
# 1.1 Happy Path
# ===========================================================================

@pytest.mark.register
def test_reg_001_valid_registration_returns_success(api_context):
    """REG-001: Valid registration with all fields returns HTTP 200/201."""
    resp = _register(api_context, _valid_payload())
    assert resp.status in (200, 201), f"Expected 200/201, got {resp.status}: {resp.text()}"


@pytest.mark.register
def test_reg_002_response_contains_registered_user_details(api_context):
    """
    REG-002:
    Successful registration returns the registered user details.
    Register API is NOT expected to return a JWT token.
    """
    payload = _valid_payload()

    resp = _register(api_context, payload)

    assert resp.status in (200, 201)

    body = resp.json()

    # Verify mandatory fields returned by Register API
    assert body.get("id") is not None
    assert isinstance(body["id"], int)

    assert body.get("email") == payload["email"]
    assert body.get("firstName") == payload["firstName"]
    assert body.get("lastName") == payload["lastName"]
    assert body.get("role") == payload["role"]
    assert body.get("bankId") == payload["bankId"]

    # Register API should NOT return authentication token
    assert "token" not in body
    assert "accessToken" not in body
    assert "access_token" not in body

@pytest.mark.register
def test_reg_003_response_email_matches_input(api_context):
    """REG-003: Response body contains email matching input."""
    email = _unique_email()
    resp = _register(api_context, _valid_payload(email=email))
    assert resp.status in (200, 201)
    body = resp.json()
    # email may be nested under 'data' or at root
    resp_email = (
        body.get("email")
        or body.get("data", {}).get("email")
        or body.get("user", {}).get("email")
    )
    if resp_email:
        assert resp_email == email, f"Email mismatch: {resp_email} != {email}"


@pytest.mark.register
def test_reg_004_role_customer_accepted(api_context):
    """REG-004: Role=CUSTOMER is accepted."""
    resp = _register(api_context, _valid_payload(role="CUSTOMER"))
    assert resp.status in (200, 201)


# ===========================================================================
# 1.2 Email Validation
# ===========================================================================

@pytest.mark.register
def test_reg_010_missing_email_returns_400(api_context):
    """REG-010: Missing email field returns HTTP 400."""
    payload = _valid_payload()
    del payload["email"]
    resp = _register(api_context, payload)
    assert resp.status == 400, f"Expected 400, got {resp.status}"


@pytest.mark.register
def test_reg_011_empty_email_returns_400(api_context):
    """REG-011: Empty string email returns HTTP 400."""
    resp = _register(api_context, _valid_payload(email=""))
    assert resp.status == 400, f"Expected 400, got {resp.status}"


@pytest.mark.register
def test_reg_012_invalid_email_format_returns_400(api_context):
    """REG-012: Invalid email format returns HTTP 400."""
    resp = _register(api_context, _valid_payload(email="notanemail"))
    assert resp.status == 400, f"Expected 400, got {resp.status}"


@pytest.mark.register
def test_reg_012b_email_missing_domain_returns_400(api_context):
    """REG-012b: Email missing domain returns HTTP 400."""
    resp = _register(api_context, _valid_payload(email="user@"))
    assert resp.status == 400, f"Expected 400, got {resp.status}"


@pytest.mark.register
def test_reg_013_duplicate_email_returns_conflict(api_context):
    """REG-013: Duplicate email returns HTTP 409 or 400 conflict."""
    email = _unique_email()
    payload = _valid_payload(email=email)
    resp1 = _register(api_context, payload)
    assert resp1.status in (200, 201)
    # Re-use same email
    payload2 = _valid_payload(email=email)
    resp2 = _register(api_context, payload2)
    assert resp2.status in (400, 409), f"Expected 400/409 for duplicate, got {resp2.status}"


# ===========================================================================
# 1.3 Password Validation
# ===========================================================================

@pytest.mark.register
def test_reg_020_missing_password_returns_400(api_context):
    """REG-020: Missing password field returns HTTP 400."""
    payload = _valid_payload()
    del payload["password"]
    resp = _register(api_context, payload)
    assert resp.status == 400


@pytest.mark.register
def test_reg_021_password_too_short_returns_400(api_context):
    """REG-021: Password too short (< 8 chars) returns HTTP 400."""
    resp = _register(api_context, _valid_payload(password="Ab1!"))
    assert resp.status == 400, f"Expected 400, got {resp.status}"


@pytest.mark.register
def test_reg_022_password_no_special_char_returns_400(api_context):
    """REG-022: Password with no special character returns HTTP 400."""
    resp = _register(api_context, _valid_payload(password="Test1234"))
    assert resp.status == 400, f"Expected 400, got {resp.status}"


@pytest.mark.register
def test_reg_023_password_no_uppercase_returns_400(api_context):
    """REG-023: Password with no uppercase letter returns HTTP 400."""
    resp = _register(api_context, _valid_payload(password="test1234!"))
    assert resp.status == 400, f"Expected 400, got {resp.status}"


@pytest.mark.register
def test_reg_024_password_no_digit_returns_400(api_context):
    """REG-024: Password with no digit returns HTTP 400."""
    resp = _register(api_context, _valid_payload(password="TestTest!"))
    assert resp.status == 400, f"Expected 400, got {resp.status}"


@pytest.mark.register
def test_reg_025_empty_password_returns_400(api_context):
    """REG-025: Empty string password returns HTTP 400."""
    resp = _register(api_context, _valid_payload(password=""))
    assert resp.status == 400, f"Expected 400, got {resp.status}"


# ===========================================================================
# 1.4 Name Validation
# ===========================================================================

@pytest.mark.register
def test_reg_030_missing_first_name_returns_400(api_context):
    """REG-030: Missing firstName returns HTTP 400."""
    payload = _valid_payload()
    del payload["firstName"]
    resp = _register(api_context, payload)
    assert resp.status == 400


@pytest.mark.register
def test_reg_031_missing_last_name_returns_400(api_context):
    """REG-031: Missing lastName returns HTTP 400."""
    payload = _valid_payload()
    del payload["lastName"]
    resp = _register(api_context, payload)
    assert resp.status == 400


@pytest.mark.register
def test_reg_032_empty_first_name_returns_400(api_context):
    """REG-032: Empty string firstName returns HTTP 400."""
    resp = _register(api_context, _valid_payload(firstName=""))
    assert resp.status == 400


@pytest.mark.register
def test_reg_033_empty_last_name_returns_400(api_context):
    """REG-033: Empty string lastName returns HTTP 400."""
    resp = _register(api_context, _valid_payload(lastName=""))
    assert resp.status == 400


# ===========================================================================
# 1.5 bankId Validation
# ===========================================================================

@pytest.mark.register
def test_reg_040_missing_bank_id_returns_400(api_context):
    """REG-040: Missing bankId returns HTTP 400."""
    payload = _valid_payload()
    del payload["bankId"]
    resp = _register(api_context, payload)
    assert resp.status == 400


@pytest.mark.register
def test_reg_041_invalid_uuid_bank_id_returns_400(api_context):
    """REG-041: Invalid UUID format for bankId returns HTTP 400."""
    resp = _register(api_context, _valid_payload(bankId="not-a-uuid"))
    assert resp.status == 400, f"Expected 400, got {resp.status}"


@pytest.mark.register
def test_reg_042_nonexistent_bank_id_returns_error(api_context):
    """REG-042: Non-existent bankId (valid UUID, wrong value) returns 400 or 404."""
    resp = _register(api_context, _valid_payload(bankId="00000000-0000-0000-0000-000000000000"))
    assert resp.status in (400, 404), f"Expected 400/404, got {resp.status}"


@pytest.mark.register
def test_reg_043_empty_bank_id_returns_400(api_context):
    """REG-043: Empty string bankId returns HTTP 400."""
    resp = _register(api_context, _valid_payload(bankId=""))
    assert resp.status == 400


# ===========================================================================
# 1.6 phoneNumber Validation
# ===========================================================================

@pytest.mark.register
def test_reg_050_missing_phone_returns_400(api_context):
    """REG-050: Missing phoneNumber returns HTTP 400."""
    payload = _valid_payload()
    del payload["phoneNumber"]
    resp = _register(api_context, payload)
    assert resp.status == 400


@pytest.mark.register
def test_reg_051_invalid_phone_format_returns_400(api_context):
    """REG-051: Invalid phone format (digits only, no country code) returns HTTP 400."""
    resp = _register(api_context, _valid_payload(phoneNumber="12345"))
    assert resp.status in (400, 422), f"Expected 400/422, got {resp.status}"


@pytest.mark.register
def test_reg_052_phone_without_plus_returns_400(api_context):
    """REG-052: Phone number without + country code prefix returns HTTP 400 or 422."""
    resp = _register(api_context, _valid_payload(phoneNumber="1234567890"))
    assert resp.status in (400, 422), f"Expected 400/422, got {resp.status}"


@pytest.mark.register
def test_reg_053_empty_phone_returns_400(api_context):
    """REG-053: Empty string phoneNumber returns HTTP 400."""
    resp = _register(api_context, _valid_payload(phoneNumber=""))
    assert resp.status == 400


# ===========================================================================
# 1.7 role Validation
# ===========================================================================

@pytest.mark.register
def test_reg_060_missing_role_returns_400(api_context):
    """REG-060: Missing role field returns HTTP 400."""
    payload = _valid_payload()
    del payload["role"]
    resp = _register(api_context, payload)
    assert resp.status == 400


@pytest.mark.register
def test_reg_061_invalid_role_value_returns_400(api_context):
    """REG-061: Invalid role value returns HTTP 400."""
    resp = _register(api_context, _valid_payload(role="SUPERADMIN"))
    assert resp.status == 400, f"Expected 400, got {resp.status}"


@pytest.mark.register
def test_reg_062_admin_role_restricted(api_context):
    """REG-062: Role=ADMIN for self-register returns HTTP 400 or 403."""
    resp = _register(api_context, _valid_payload(role="ADMIN"))
    assert resp.status in (400, 403), f"Expected 400/403, got {resp.status}"


@pytest.mark.register
def test_reg_063_empty_role_returns_400(api_context):
    """REG-063: Empty string role returns HTTP 400."""
    resp = _register(api_context, _valid_payload(role=""))
    assert resp.status == 400


# ===========================================================================
# 1.8 Edge Cases
# ===========================================================================

@pytest.mark.register
def test_reg_070_empty_body_returns_400(api_context):
    """REG-070: Empty JSON body {} returns HTTP 400."""
    resp = _register(api_context, {})
    assert resp.status == 400


@pytest.mark.register
def test_reg_071_extra_field_is_ignored_or_rejected(api_context):
    """REG-071: Unknown extra field in body — accepted (200/201) or rejected (400)."""
    payload = _valid_payload(unknownField="should-be-ignored")
    resp = _register(api_context, payload)
    assert resp.status in (200, 201, 400), f"Unexpected status {resp.status}"


@pytest.mark.register
def test_reg_072_missing_content_type_returns_error(api_context):
    """REG-072: Missing Content-Type header returns HTTP 400 or 415."""
    resp = _register(api_context, _valid_payload(), headers={})
    assert resp.status in (400, 415), f"Expected 400/415, got {resp.status}"


@pytest.mark.register
def test_reg_073_plain_text_body_returns_error(api_context):
    """REG-073: Non-JSON request body returns HTTP 400 or 415."""
    resp = api_context.post(
        "/api/auth/register",
        data="this is not json",
        headers={"Content-Type": "text/plain"},
    )
    assert resp.status in (400, 415), f"Expected 400/415, got {resp.status}"


@pytest.mark.register
def test_reg_074_null_values_return_400(api_context):
    """REG-074: null values for required fields return HTTP 400."""
    payload = {
        "email": None,
        "password": None,
        "firstName": None,
        "lastName": None,
        "bankId": None,
        "phoneNumber": None,
        "role": None,
    }
    resp = _register(api_context, payload)
    assert resp.status == 400
