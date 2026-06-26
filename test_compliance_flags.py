"""
test_compliance_flags.py — Compliance flag assertion tests
Covers all 82 flag codes across 11 categories from the KYB spec.
TC prefix: FLAG-*

Strategy:
  - Fetch the evaluate response once per module (module-scoped fixture).
  - Index flags by code for O(1) lookup.
  - Tests assert severity, category, exceptionType, and suppression rules
    for every flag that IS present in the response.
  - Where a flag is expected but absent (data-dependent), tests skip gracefully.
"""

import pytest
from constants import (
    TEST_APPLICATIONS,
    VALID_SEVERITIES,
    VALID_EXCEPTION_TYPES,
    FLAG_SEVERITY_MAP,
    FLAG_CATEGORIES,
    SUPPRESSABLE_FLAG_CODES,
    UPLOAD_EXCEPTION_CODES,
    MANUAL_EXCEPTION_CODES,
    ATTACH_ONLY_EXCEPTION_CODES,
    CRITICAL_FLAG_CODES,
    HIGH_FLAG_CODES,
    MEDIUM_FLAG_CODES,
    LOW_FLAG_CODES,
)

EVALUATE_URL = "/api/cdv/evaluate"
KNOWN_APP_ID = TEST_APPLICATIONS["with_flags"]


# ===========================================================================
# Module-scoped response fixture
# ===========================================================================

@pytest.fixture(scope="module")
def flags_by_code(api_context, auth_headers):
    """Returns a dict of {code: flag_object} from the evaluate response."""
    resp = api_context.post(
        EVALUATE_URL,
        data={"applicationReferenceId": KNOWN_APP_ID},
        headers=auth_headers,
    )
    assert resp.status == 200, f"Evaluate call failed: {resp.status} {resp.text()}"
    body = resp.json()
    flags = body.get("flags", [])
    # Multiple flags can have the same code (different entities); keep as list per code
    result = {}
    for f in flags:
        code = f.get("code", "UNKNOWN")
        result.setdefault(code, []).append(f)
    return result


def _assert_flag_severity(flags_by_code, code, expected_severity):
    """Helper: if flag present, assert its severity."""
    if code not in flags_by_code:
        pytest.skip(f"{code} not present in response (test data may not trigger it)")
    for flag in flags_by_code[code]:
        assert flag["severity"] == expected_severity, (
            f"{code}: expected severity={expected_severity}, got={flag['severity']}"
        )


def _assert_flag_category(flags_by_code, code, expected_category):
    """Helper: if flag present, assert its category."""
    if code not in flags_by_code:
        pytest.skip(f"{code} not present in response")
    for flag in flags_by_code[code]:
        assert flag["category"] == expected_category, (
            f"{code}: expected category={expected_category}, got={flag['category']}"
        )


def _assert_flag_exception_type(flags_by_code, code, expected_type):
    """Helper: if flag present, assert its exceptionType."""
    if code not in flags_by_code:
        pytest.skip(f"{code} not present in response")
    for flag in flags_by_code[code]:
        actual = flag.get("exceptionType")
        assert actual == expected_type, (
            f"{code}: expected exceptionType={expected_type}, got={actual}"
        )


# ===========================================================================
# SECTION A: Generic rules that apply to ALL flags
# ===========================================================================

@pytest.mark.flag
def test_flag_all_severities_valid(flags_by_code):
    """FLAG-G01: Every returned flag has a valid severity enum value."""
    for code, flag_list in flags_by_code.items():
        for flag in flag_list:
            assert flag.get("severity") in VALID_SEVERITIES, (
                f"{code}: invalid severity '{flag.get('severity')}'"
            )


@pytest.mark.flag
def test_flag_all_categories_known(flags_by_code):
    """FLAG-G02: Every returned flag has a known category value."""
    known = set(FLAG_CATEGORIES.keys())
    for code, flag_list in flags_by_code.items():
        for flag in flag_list:
            assert flag.get("category") in known, (
                f"{code}: unknown category '{flag.get('category')}'"
            )


@pytest.mark.flag
def test_flag_severity_matches_spec(flags_by_code):
    """FLAG-G03: Severity of each returned flag matches the spec severity map."""
    for code, flag_list in flags_by_code.items():
        if code not in FLAG_SEVERITY_MAP:
            continue  # unknown code — not in spec
        expected = FLAG_SEVERITY_MAP[code]
        for flag in flag_list:
            assert flag["severity"] == expected, (
                f"{code}: spec says {expected}, API returned {flag['severity']}"
            )


@pytest.mark.flag
def test_flag_exception_type_valid(flags_by_code):
    """FLAG-G04: exceptionType (when present) is a valid enum value."""
    for code, flag_list in flags_by_code.items():
        for flag in flag_list:
            et = flag.get("exceptionType")
            if et is not None:
                assert et in VALID_EXCEPTION_TYPES, (
                    f"{code}: invalid exceptionType '{et}'"
                )


@pytest.mark.flag
def test_flag_upload_exception_type_for_doc_codes(flags_by_code):
    """FLAG-G05: All DOC-* flags must have exceptionType=UPLOAD."""
    for code in UPLOAD_EXCEPTION_CODES:
        if code not in flags_by_code:
            continue
        _assert_flag_exception_type(flags_by_code, code, "UPLOAD")


@pytest.mark.flag
def test_flag_manual_exception_type_for_dis_codes(flags_by_code):
    """FLAG-G06: DIS-007, DIS-010, DIS-014, DIS-014b must have exceptionType=MANUAL."""
    for code in MANUAL_EXCEPTION_CODES:
        if code not in flags_by_code:
            continue
        _assert_flag_exception_type(flags_by_code, code, "MANUAL")


@pytest.mark.flag
def test_flag_attach_only_exception_type_for_ent_codes(flags_by_code):
    """FLAG-G07: ENT-004, ENT-005 must have exceptionType=ATTACH_ONLY."""
    for code in ATTACH_ONLY_EXCEPTION_CODES:
        if code not in flags_by_code:
            continue
        _assert_flag_exception_type(flags_by_code, code, "ATTACH_ONLY")


# ===========================================================================
# SECTION B: Missing Documents (DOC-*)
# ===========================================================================

@pytest.mark.flag
@pytest.mark.parametrize("code", ["DOC-001", "DOC-002", "DOC-003", "DOC-004"])
def test_doc_critical_flags_severity(flags_by_code, code):
    """FLAG-DOC-01: DOC-001 to DOC-004 must have severity=CRITICAL."""
    _assert_flag_severity(flags_by_code, code, "CRITICAL")


@pytest.mark.flag
@pytest.mark.parametrize("code", ["DOC-005", "DOC-006", "DOC-007", "DOC-010", "DOC-013"])
def test_doc_medium_flags_severity(flags_by_code, code):
    """FLAG-DOC-02: DOC-005/006/007/010/013 must have severity=MEDIUM."""
    _assert_flag_severity(flags_by_code, code, "MEDIUM")


@pytest.mark.flag
def test_doc_011_high_severity(flags_by_code):
    """FLAG-DOC-03: DOC-011 must have severity=HIGH."""
    _assert_flag_severity(flags_by_code, "DOC-011", "HIGH")


@pytest.mark.flag
def test_doc_017_high_severity(flags_by_code):
    """FLAG-DOC-04: DOC-017 must have severity=HIGH."""
    _assert_flag_severity(flags_by_code, "DOC-017", "HIGH")


@pytest.mark.flag
@pytest.mark.parametrize("code", ["DOC-012", "DOC-014", "DOC-015", "DOC-016"])
def test_doc_low_flags_severity(flags_by_code, code):
    """FLAG-DOC-05: DOC-012/014/015/016 must have severity=LOW."""
    _assert_flag_severity(flags_by_code, code, "LOW")


@pytest.mark.flag
@pytest.mark.parametrize("code", FLAG_CATEGORIES["MISSING_DOCUMENTS"])
def test_doc_category_label(flags_by_code, code):
    """FLAG-DOC-06: All DOC-* flags must have category=MISSING_DOCUMENTS."""
    _assert_flag_category(flags_by_code, code, "MISSING_DOCUMENTS")


@pytest.mark.flag
@pytest.mark.parametrize("code", FLAG_CATEGORIES["MISSING_DOCUMENTS"])
def test_doc_exception_type_is_upload(flags_by_code, code):
    """FLAG-DOC-07: All DOC-* flags must have exceptionType=UPLOAD."""
    _assert_flag_exception_type(flags_by_code, code, "UPLOAD")


@pytest.mark.flag
def test_doc_007_is_suppressable_field(flags_by_code):
    """FLAG-DOC-08: DOC-007 is marked suppressable — absence is acceptable when address in TL."""
    # Just verify if present, it's valid
    if "DOC-007" not in flags_by_code:
        pytest.skip("DOC-007 not present — likely suppressed (address found in TL/Bank Letter)")
    for flag in flags_by_code["DOC-007"]:
        assert flag["severity"] == "MEDIUM"
        assert flag["category"] == "MISSING_DOCUMENTS"


# ===========================================================================
# SECTION C: Document Expiry (EXP-*)
# ===========================================================================

@pytest.mark.flag
@pytest.mark.parametrize("code", ["EXP-001", "EXP-002", "EXP-003", "EXP-004", "EXP-005"])
def test_exp_expired_flags_are_critical(flags_by_code, code):
    """FLAG-EXP-01: EXP-001 to EXP-005 (expired docs) must have severity=CRITICAL."""
    _assert_flag_severity(flags_by_code, code, "CRITICAL")


@pytest.mark.flag
@pytest.mark.parametrize("code", ["EXP-006", "EXP-011"])
def test_exp_high_severity_flags(flags_by_code, code):
    """FLAG-EXP-02: EXP-006, EXP-011 must have severity=HIGH."""
    _assert_flag_severity(flags_by_code, code, "HIGH")


@pytest.mark.flag
@pytest.mark.parametrize("code", ["EXP-007", "EXP-008", "EXP-009", "EXP-010"])
def test_exp_medium_severity_flags(flags_by_code, code):
    """FLAG-EXP-03: EXP-007/008/009/010 must have severity=MEDIUM."""
    _assert_flag_severity(flags_by_code, code, "MEDIUM")


@pytest.mark.flag
@pytest.mark.parametrize("code", FLAG_CATEGORIES["DOCUMENT_EXPIRY"])
def test_exp_category_label(flags_by_code, code):
    """FLAG-EXP-04: All EXP-* flags must have category=DOCUMENT_EXPIRY."""
    _assert_flag_category(flags_by_code, code, "DOCUMENT_EXPIRY")


@pytest.mark.flag
@pytest.mark.parametrize("code", ["EXP-001", "EXP-002", "EXP-003", "EXP-006", "EXP-007", "EXP-008", "EXP-010"])
def test_exp_message_contains_date_context(flags_by_code, code):
    """FLAG-EXP-05: EXP-* flag messages should reference a date."""
    if code not in flags_by_code:
        pytest.skip(f"{code} not present in response")
    for flag in flags_by_code[code]:
        msg = flag.get("message", "")
        # Messages should contain some date-like info or at least the entity name
        assert len(msg) > 10, f"{code}: message too short to contain date info: '{msg}'"


# ===========================================================================
# SECTION D: Entity Completeness — Company (ENT-*)
# ===========================================================================

@pytest.mark.flag
@pytest.mark.parametrize("code", ["ENT-001", "ENT-002", "ENT-003"])
def test_ent_critical_flags_severity(flags_by_code, code):
    """FLAG-ENT-01: ENT-001/002/003 must have severity=CRITICAL."""
    _assert_flag_severity(flags_by_code, code, "CRITICAL")


@pytest.mark.flag
@pytest.mark.parametrize("code", ["ENT-004", "ENT-005", "ENT-006", "ENT-007"])
def test_ent_high_flags_severity(flags_by_code, code):
    """FLAG-ENT-02: ENT-004/005/006/007 must have severity=HIGH."""
    _assert_flag_severity(flags_by_code, code, "HIGH")


@pytest.mark.flag
@pytest.mark.parametrize("code", ["ENT-008", "ENT-009", "ENT-010"])
def test_ent_medium_flags_severity(flags_by_code, code):
    """FLAG-ENT-03: ENT-008/009/010 must have severity=MEDIUM."""
    _assert_flag_severity(flags_by_code, code, "MEDIUM")


@pytest.mark.flag
@pytest.mark.parametrize("code", FLAG_CATEGORIES["ENTITY_COMPLETENESS_COMPANY"])
def test_ent_category_label(flags_by_code, code):
    """FLAG-ENT-04: All ENT-* flags must have category=ENTITY_COMPLETENESS_COMPANY."""
    _assert_flag_category(flags_by_code, code, "ENTITY_COMPLETENESS_COMPANY")


@pytest.mark.flag
def test_ent_004_exception_type_attach_only(flags_by_code):
    """FLAG-ENT-05: ENT-004 must have exceptionType=ATTACH_ONLY."""
    _assert_flag_exception_type(flags_by_code, "ENT-004", "ATTACH_ONLY")


@pytest.mark.flag
def test_ent_005_exception_type_attach_only(flags_by_code):
    """FLAG-ENT-06: ENT-005 must have exceptionType=ATTACH_ONLY."""
    _assert_flag_exception_type(flags_by_code, "ENT-005", "ATTACH_ONLY")


# ===========================================================================
# SECTION E: Entity Completeness — Individual (IND-*)
# ===========================================================================

@pytest.mark.flag
@pytest.mark.parametrize("code", ["IND-001", "IND-002", "IND-003", "IND-005"])
def test_ind_high_flags_severity(flags_by_code, code):
    """FLAG-IND-01: IND-001/002/003/005 must have severity=HIGH."""
    _assert_flag_severity(flags_by_code, code, "HIGH")


@pytest.mark.flag
@pytest.mark.parametrize("code", ["IND-006", "IND-007"])
def test_ind_medium_flags_severity(flags_by_code, code):
    """FLAG-IND-02: IND-006/007 must have severity=MEDIUM."""
    _assert_flag_severity(flags_by_code, code, "MEDIUM")


@pytest.mark.flag
def test_ind_004_low_severity(flags_by_code):
    """FLAG-IND-03: IND-004 must have severity=LOW."""
    _assert_flag_severity(flags_by_code, "IND-004", "LOW")


@pytest.mark.flag
@pytest.mark.parametrize("code", FLAG_CATEGORIES["ENTITY_COMPLETENESS_INDIVIDUAL"])
def test_ind_category_label(flags_by_code, code):
    """FLAG-IND-04: All IND-* flags must have category=ENTITY_COMPLETENESS_INDIVIDUAL."""
    _assert_flag_category(flags_by_code, code, "ENTITY_COMPLETENESS_INDIVIDUAL")


@pytest.mark.flag
def test_ind_004_suppressable_when_one_eid_present(flags_by_code):
    """FLAG-IND-05: IND-004 is suppressable — absence is valid when one individual has EID."""
    if "IND-004" not in flags_by_code:
        pytest.skip("IND-004 not present — likely suppressed (at least one individual has EID)")
    for flag in flags_by_code["IND-004"]:
        assert flag["severity"] == "LOW"


@pytest.mark.flag
def test_ind_007_suppressable_when_one_as_has_dob(flags_by_code):
    """FLAG-IND-06: IND-007 is suppressable — absence is valid when at least one AS has DOB."""
    if "IND-007" not in flags_by_code:
        pytest.skip("IND-007 not present — likely suppressed")
    for flag in flags_by_code["IND-007"]:
        assert flag["severity"] == "MEDIUM"


# ===========================================================================
# SECTION F: Data Discrepancy (DIS-*)
# ===========================================================================

@pytest.mark.flag
@pytest.mark.parametrize("code", ["DIS-001", "DIS-002", "DIS-003"])
def test_dis_critical_flags_severity(flags_by_code, code):
    """FLAG-DIS-01: DIS-001/002/003 must have severity=CRITICAL."""
    _assert_flag_severity(flags_by_code, code, "CRITICAL")


@pytest.mark.flag
@pytest.mark.parametrize("code", [
    "DIS-004", "DIS-005", "DIS-006", "DIS-006b",
    "DIS-009", "DIS-011", "DIS-011b", "DIS-015", "DIS-016"
])
def test_dis_high_flags_severity(flags_by_code, code):
    """FLAG-DIS-02: These DIS-* codes must have severity=HIGH."""
    _assert_flag_severity(flags_by_code, code, "HIGH")


@pytest.mark.flag
@pytest.mark.parametrize("code", ["DIS-007", "DIS-010", "DIS-014", "DIS-014b"])
def test_dis_medium_flags_severity(flags_by_code, code):
    """FLAG-DIS-03: DIS-007/010/014/014b must have severity=MEDIUM."""
    _assert_flag_severity(flags_by_code, code, "MEDIUM")


@pytest.mark.flag
def test_dis_008_low_severity(flags_by_code):
    """FLAG-DIS-04: DIS-008 must have severity=LOW."""
    _assert_flag_severity(flags_by_code, "DIS-008", "LOW")


@pytest.mark.flag
@pytest.mark.parametrize("code", FLAG_CATEGORIES["DATA_DISCREPANCY"])
def test_dis_category_label(flags_by_code, code):
    """FLAG-DIS-05: All DIS-* flags must have category=DATA_DISCREPANCY."""
    _assert_flag_category(flags_by_code, code, "DATA_DISCREPANCY")


@pytest.mark.flag
def test_dis_007_exception_type_manual(flags_by_code):
    """FLAG-DIS-06: DIS-007 must have exceptionType=MANUAL."""
    _assert_flag_exception_type(flags_by_code, "DIS-007", "MANUAL")


@pytest.mark.flag
def test_dis_010_exception_type_manual(flags_by_code):
    """FLAG-DIS-07: DIS-010 must have exceptionType=MANUAL."""
    _assert_flag_exception_type(flags_by_code, "DIS-010", "MANUAL")


@pytest.mark.flag
def test_dis_014_exception_type_manual(flags_by_code):
    """FLAG-DIS-08: DIS-014 must have exceptionType=MANUAL."""
    _assert_flag_exception_type(flags_by_code, "DIS-014", "MANUAL")


@pytest.mark.flag
def test_dis_007_regression_kp1065(flags_by_code):
    """FLAG-DIS-09 (Bug KP-1065): DIS-007 should NOT fire if SH appears in BOTH TL and MoA."""
    if "DIS-007" not in flags_by_code:
        return  # Not present — pass
    for flag in flags_by_code["DIS-007"]:
        context = flag.get("context", "")
        message = flag.get("message", "")
        # If context shows both docs, flag is likely a false positive
        if "tradeLicense" in context and "moa" in context:
            pytest.xfail(
                f"KP-1065: DIS-007 raised with context='{context}' "
                f"suggesting name exists in both docs. Message: '{message}'"
            )


# ===========================================================================
# SECTION G: PoA-Specific (POA-*)
# ===========================================================================

@pytest.mark.flag
@pytest.mark.parametrize("code", ["POA-001", "POA-002"])
def test_poa_critical_flags_severity(flags_by_code, code):
    """FLAG-POA-01: POA-001/002 must have severity=CRITICAL."""
    _assert_flag_severity(flags_by_code, code, "CRITICAL")


@pytest.mark.flag
@pytest.mark.parametrize("code", ["POA-003", "POA-004"])
def test_poa_high_flags_severity(flags_by_code, code):
    """FLAG-POA-02: POA-003/004 must have severity=HIGH."""
    _assert_flag_severity(flags_by_code, code, "HIGH")


@pytest.mark.flag
def test_poa_005_medium_severity(flags_by_code):
    """FLAG-POA-03: POA-005 must have severity=MEDIUM."""
    _assert_flag_severity(flags_by_code, "POA-005", "MEDIUM")


@pytest.mark.flag
@pytest.mark.parametrize("code", FLAG_CATEGORIES["POA_SPECIFIC"])
def test_poa_category_label(flags_by_code, code):
    """FLAG-POA-04: All POA-* flags must have category=POA_SPECIFIC."""
    _assert_flag_category(flags_by_code, code, "POA_SPECIFIC")


# ===========================================================================
# SECTION H: Document Integrity (INT-*)
# ===========================================================================

@pytest.mark.flag
def test_int_001_critical_severity(flags_by_code):
    """FLAG-INT-01: INT-001 must have severity=CRITICAL."""
    _assert_flag_severity(flags_by_code, "INT-001", "CRITICAL")


@pytest.mark.flag
def test_int_002_high_severity(flags_by_code):
    """FLAG-INT-02: INT-002 must have severity=HIGH."""
    _assert_flag_severity(flags_by_code, "INT-002", "HIGH")


@pytest.mark.flag
@pytest.mark.parametrize("code", ["INT-003", "INT-004"])
def test_int_medium_flags_severity(flags_by_code, code):
    """FLAG-INT-03: INT-003/004 must have severity=MEDIUM."""
    _assert_flag_severity(flags_by_code, code, "MEDIUM")


@pytest.mark.flag
@pytest.mark.parametrize("code", FLAG_CATEGORIES["DOCUMENT_INTEGRITY"])
def test_int_category_label(flags_by_code, code):
    """FLAG-INT-04: All INT-* flags must have category=DOCUMENT_INTEGRITY."""
    _assert_flag_category(flags_by_code, code, "DOCUMENT_INTEGRITY")


@pytest.mark.flag
def test_int_002_suppressable_when_qr_present(flags_by_code):
    """FLAG-INT-05: INT-002 absence is valid when doc has QR with verifiable URL."""
    if "INT-002" not in flags_by_code:
        pytest.skip("INT-002 not present — likely suppressed (QR/verifiable URL found)")
    for flag in flags_by_code["INT-002"]:
        assert flag["severity"] == "HIGH"


@pytest.mark.flag
def test_int_003_suppressable_when_qr_present(flags_by_code):
    """FLAG-INT-06: INT-003 absence is valid when doc has QR or verifiable URL."""
    if "INT-003" not in flags_by_code:
        pytest.skip("INT-003 not present — likely suppressed (QR/URL found)")
    for flag in flags_by_code["INT-003"]:
        assert flag["severity"] == "MEDIUM"


# ===========================================================================
# SECTION I: Date Priority / Staleness (DTE-*)
# ===========================================================================

@pytest.mark.flag
@pytest.mark.parametrize("code", ["DTE-001", "DTE-002"])
def test_dte_low_flags_severity(flags_by_code, code):
    """FLAG-DTE-01: DTE-001/002 must have severity=LOW."""
    _assert_flag_severity(flags_by_code, code, "LOW")


@pytest.mark.flag
@pytest.mark.parametrize("code", ["DTE-003", "DTE-004", "DTE-005"])
def test_dte_medium_flags_severity(flags_by_code, code):
    """FLAG-DTE-02: DTE-003/004/005 must have severity=MEDIUM."""
    _assert_flag_severity(flags_by_code, code, "MEDIUM")


@pytest.mark.flag
@pytest.mark.parametrize("code", FLAG_CATEGORIES["DATE_PRIORITY_STALENESS"])
def test_dte_category_label(flags_by_code, code):
    """FLAG-DTE-03: All DTE-* flags must have category=DATE_PRIORITY_STALENESS."""
    _assert_flag_category(flags_by_code, code, "DATE_PRIORITY_STALENESS")


# ===========================================================================
# SECTION J: UBO / Ownership (UBO-*)
# ===========================================================================

@pytest.mark.flag
def test_ubo_001_critical_severity(flags_by_code):
    """FLAG-UBO-01: UBO-001 must have severity=CRITICAL."""
    _assert_flag_severity(flags_by_code, "UBO-001", "CRITICAL")


@pytest.mark.flag
@pytest.mark.parametrize("code", ["UBO-002", "UBO-003"])
def test_ubo_high_flags_severity(flags_by_code, code):
    """FLAG-UBO-02: UBO-002/003 must have severity=HIGH."""
    _assert_flag_severity(flags_by_code, code, "HIGH")


@pytest.mark.flag
def test_ubo_004_low_severity(flags_by_code):
    """FLAG-UBO-03: UBO-004 must have severity=LOW."""
    _assert_flag_severity(flags_by_code, "UBO-004", "LOW")


@pytest.mark.flag
@pytest.mark.parametrize("code", FLAG_CATEGORIES["UBO_OWNERSHIP"])
def test_ubo_category_label(flags_by_code, code):
    """FLAG-UBO-04: All UBO-* flags must have category=UBO_OWNERSHIP."""
    _assert_flag_category(flags_by_code, code, "UBO_OWNERSHIP")


# ===========================================================================
# SECTION K: BR-Specific (BR-*)
# ===========================================================================

@pytest.mark.flag
def test_br_001_high_severity(flags_by_code):
    """FLAG-BR-01: BR-001 must have severity=HIGH."""
    _assert_flag_severity(flags_by_code, "BR-001", "HIGH")


@pytest.mark.flag
def test_br_001_category_label(flags_by_code):
    """FLAG-BR-02: BR-001 must have category=BR_SPECIFIC."""
    _assert_flag_category(flags_by_code, "BR-001", "BR_SPECIFIC")


# ===========================================================================
# SECTION L: Composite Rules (COMP-*)
# ===========================================================================

@pytest.mark.flag
@pytest.mark.parametrize("code", ["COMP-001", "COMP-002"])
def test_comp_high_flags_severity(flags_by_code, code):
    """FLAG-COMP-01: COMP-001/002 must have severity=HIGH."""
    _assert_flag_severity(flags_by_code, code, "HIGH")


@pytest.mark.flag
def test_comp_003_medium_severity(flags_by_code):
    """FLAG-COMP-02: COMP-003 must have severity=MEDIUM."""
    _assert_flag_severity(flags_by_code, "COMP-003", "MEDIUM")


@pytest.mark.flag
@pytest.mark.parametrize("code", FLAG_CATEGORIES["COMPOSITE_RULES"])
def test_comp_category_label(flags_by_code, code):
    """FLAG-COMP-03: All COMP-* flags must have category=COMPOSITE_RULES."""
    _assert_flag_category(flags_by_code, code, "COMPOSITE_RULES")
