"""
constants.py — All static values, flag codes, and test application IDs.
Update TEST_APPLICATIONS with real UUIDs from your environment.
"""

BASE_URL = "https://api-unified-portal-revamp.gamechange.dev"

BANK_ID = "9c5c6084-7df4-4041-8d8c-aa93a57bcf2b"

# JWT Token for authenticated APIs
AUTH_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJiYW5rSWQiOiI5YzVjNjA4NC03ZGY0LTQwNDEtOGQ4Yy1hYTkzYTU3YmNmMmIiLCJlbWFpbCI6ImN1c3QxOTZAZ2FyZ2kuY29tIiwiaGllcmFyY2h5UGF0aCI6Ii8yNTYvIiwicm9sZSI6IkNVU1RPTUVSIiwidXNlcklkIjoyNTYsImlhdCI6MTc4MjM5Mzc3NSwiZXhwIjoxNzgyNDgwMTc1fQ.ONmgEC1b7nxFtECrPD6VndtcfzEWVMGbRJeM3-W5hI0"

# ---------------------------------------------------------------------------
# Known applicationReferenceIds — update with real values from your test env
# ---------------------------------------------------------------------------
TEST_APPLICATIONS = {
    "with_flags": "9f5e0791-88c0-4d80-b8af-a31452032651",
    "clean": "00000000-0000-0000-0000-000000000000",  # replace with a clean app
}

# ---------------------------------------------------------------------------
# Enum constraints from the API spec
# ---------------------------------------------------------------------------
VALID_SEVERITIES = {"CRITICAL", "HIGH", "MEDIUM", "LOW"}
VALID_STATUSES = {"PENDING", "RESOLVED"}
VALID_EXCEPTION_TYPES = {"UPLOAD", "MANUAL", "ATTACH_ONLY", "NOT_APPLICABLE"}
VALID_DOC_REQUIREMENTS = {"Mandatory", "Optional", "NOT_APPLICABLE"}

# ---------------------------------------------------------------------------
# Flag codes grouped by severity
# ---------------------------------------------------------------------------
CRITICAL_FLAG_CODES = [
    "DOC-001", "DOC-002", "DOC-003", "DOC-004",
    "EXP-001", "EXP-002", "EXP-003", "EXP-004", "EXP-005",
    "ENT-001", "ENT-002", "ENT-003",
    "DIS-001", "DIS-002", "DIS-003",
    "POA-001", "POA-002",
    "INT-001",
    "UBO-001",
]

HIGH_FLAG_CODES = [
    "DOC-011", "DOC-017",
    "EXP-006", "EXP-011",
    "ENT-004", "ENT-005", "ENT-006", "ENT-007",
    "IND-001", "IND-002", "IND-003", "IND-005",
    "DIS-004", "DIS-005", "DIS-006", "DIS-006b", "DIS-009",
    "DIS-011", "DIS-011b", "DIS-015", "DIS-016",
    "POA-003", "POA-004",
    "INT-002",
    "UBO-002", "UBO-003",
    "BR-001",
    "COMP-001", "COMP-002",
]

MEDIUM_FLAG_CODES = [
    "DOC-005", "DOC-006", "DOC-007", "DOC-010", "DOC-013",
    "EXP-007", "EXP-008", "EXP-009", "EXP-010",
    "ENT-008", "ENT-009", "ENT-010",
    "IND-006", "IND-007",
    "DIS-007", "DIS-010", "DIS-014", "DIS-014b",
    "POA-005",
    "INT-003", "INT-004",
    "DTE-003", "DTE-004", "DTE-005",
    "COMP-003",
]

LOW_FLAG_CODES = [
    "DOC-012", "DOC-014", "DOC-015", "DOC-016",
    "IND-004",
    "DIS-008",
    "DTE-001", "DTE-002",
    "UBO-004",
]

# ---------------------------------------------------------------------------
# Flag codes that are suppressable
# ---------------------------------------------------------------------------
SUPPRESSABLE_FLAG_CODES = [
    "DOC-007",   # Suppress when full company address present in TL or Bank Letter
    "DOC-010",   # Flag only when Applicant Role = PoA Holder
    "DOC-013",   # Suppress if at least ONE assignee has a valid passport
    "IND-004",   # Suppress if at least ONE individual has a valid EID
    "IND-007",   # Suppress if at least one AS has DOB
    "INT-002",   # Suppress when doc has QR with verifiable URL
    "INT-003",   # Suppress when doc has QR or verifiable URL
    "DIS-015",   # Suppress for Mashreq when case type = Flexi
]

# ---------------------------------------------------------------------------
# Flag codes that must use exceptionType = UPLOAD
# ---------------------------------------------------------------------------
UPLOAD_EXCEPTION_CODES = [
    "DOC-001", "DOC-002", "DOC-003", "DOC-004", "DOC-005",
    "DOC-006", "DOC-007", "DOC-010", "DOC-011", "DOC-012",
    "DOC-013", "DOC-014", "DOC-015", "DOC-016", "DOC-017",
]

# ---------------------------------------------------------------------------
# Flag codes that must use exceptionType = MANUAL
# ---------------------------------------------------------------------------
MANUAL_EXCEPTION_CODES = [
    "DIS-007", "DIS-010", "DIS-014", "DIS-014b",
]

# ---------------------------------------------------------------------------
# Flag codes that must use exceptionType = ATTACH_ONLY
# ---------------------------------------------------------------------------
ATTACH_ONLY_EXCEPTION_CODES = [
    "ENT-004", "ENT-005",
]

# ---------------------------------------------------------------------------
# Category mappings
# ---------------------------------------------------------------------------
FLAG_CATEGORIES = {
    "MISSING_DOCUMENTS": [
        "DOC-001", "DOC-002", "DOC-003", "DOC-004", "DOC-005",
        "DOC-006", "DOC-007", "DOC-010", "DOC-011", "DOC-012",
        "DOC-013", "DOC-014", "DOC-015", "DOC-016", "DOC-017",
    ],
    "DOCUMENT_EXPIRY": [
        "EXP-001", "EXP-002", "EXP-003", "EXP-004", "EXP-005",
        "EXP-006", "EXP-007", "EXP-008", "EXP-009", "EXP-010", "EXP-011",
    ],
    "ENTITY_COMPLETENESS_COMPANY": [
        "ENT-001", "ENT-002", "ENT-003", "ENT-004", "ENT-005",
        "ENT-006", "ENT-007", "ENT-008", "ENT-009", "ENT-010",
    ],
    "ENTITY_COMPLETENESS_INDIVIDUAL": [
        "IND-001", "IND-002", "IND-003", "IND-004",
        "IND-005", "IND-006", "IND-007",
    ],
    "DATA_DISCREPANCY": [
        "DIS-001", "DIS-002", "DIS-003", "DIS-004", "DIS-005",
        "DIS-006", "DIS-006b", "DIS-007", "DIS-008", "DIS-009",
        "DIS-010", "DIS-011", "DIS-011b", "DIS-014", "DIS-014b",
        "DIS-015", "DIS-016",
    ],
    "POA_SPECIFIC": [
        "POA-001", "POA-002", "POA-003", "POA-004", "POA-005",
    ],
    "DOCUMENT_INTEGRITY": [
        "INT-001", "INT-002", "INT-003", "INT-004",
    ],
    "DATE_PRIORITY_STALENESS": [
        "DTE-001", "DTE-002", "DTE-003", "DTE-004", "DTE-005",
    ],
    "UBO_OWNERSHIP": [
        "UBO-001", "UBO-002", "UBO-003", "UBO-004",
    ],
    "BR_SPECIFIC": [
        "BR-001",
    ],
    "COMPOSITE_RULES": [
        "COMP-001", "COMP-002", "COMP-003",
    ],
}

# ---------------------------------------------------------------------------
# All flag codes — flat list
# ---------------------------------------------------------------------------
ALL_FLAG_CODES = [code for codes in FLAG_CATEGORIES.values() for code in codes]

# ---------------------------------------------------------------------------
# Severity map per flag code
# ---------------------------------------------------------------------------
FLAG_SEVERITY_MAP = {}
for code in CRITICAL_FLAG_CODES:
    FLAG_SEVERITY_MAP[code] = "CRITICAL"
for code in HIGH_FLAG_CODES:
    FLAG_SEVERITY_MAP[code] = "HIGH"
for code in MEDIUM_FLAG_CODES:
    FLAG_SEVERITY_MAP[code] = "MEDIUM"
for code in LOW_FLAG_CODES:
    FLAG_SEVERITY_MAP[code] = "LOW"

# ---------------------------------------------------------------------------
# Valid password for tests
# ---------------------------------------------------------------------------
VALID_PASSWORD = "Test1234!"
VALID_PHONE = "+1234567890"
VALID_FIRST_NAME = "John"
VALID_LAST_NAME = "Doe"
VALID_ROLE = "CUSTOMER"
