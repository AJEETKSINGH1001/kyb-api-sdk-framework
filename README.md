# KYB API Test Framework
## Playwright + Python · pytest · No browser required

---

## Project Structure

```
kyb_api_tests/
├── conftest.py              # Session fixtures: api_context, auth_token, evaluate
├── constants.py             # All flag codes, severities, categories, test app IDs
├── test_register.py         # 30+ tests for POST /api/auth/register
├── test_cdv_evaluate.py     # 25+ tests for POST /api/cdv/evaluate (auth, schema, regression)
├── test_compliance_flags.py # 70+ flag assertion tests for all 82 KYB flag codes
├── pytest.ini               # pytest configuration
├── requirements.txt         # Python dependencies
└── README.md                # This file
```

---

## Setup in PyCharm

### Step 1 — Create a virtual environment
Open the project folder in PyCharm, then in Terminal:

```bash
python -m venv venv
```

Activate it:
- **Windows:** `venv\Scripts\activate`
- **Mac/Linux:** `source venv/bin/activate`

### Step 2 — Install dependencies

```bash
pip install -r requirements.txt
playwright install chromium
```
> Note: `playwright install` is required even for API-only tests (it installs the runtime).

### Step 3 — Configure PyCharm test runner
1. Go to **Settings → Tools → Python Integrated Tools**
2. Set **Default test runner** to `pytest`
3. PyCharm will auto-discover all `test_*.py` files

---

## Running Tests

### Run all tests
```bash
pytest
```

### Run with HTML report
```bash
pytest --html=report.html --self-contained-html
```

### Run only Register tests
```bash
pytest test_register.py -v
```

### Run only CDV Evaluate tests
```bash
pytest test_cdv_evaluate.py -v
```

### Run only flag assertion tests
```bash
pytest test_compliance_flags.py -v
```

### Run by marker
```bash
pytest -m register        # all register tests
pytest -m evaluate        # all evaluate tests
pytest -m flag            # all compliance flag tests
pytest -m schema          # response schema validation
pytest -m regression      # regression tests (KP-1065, KP-1066, KP-1067)
```

### Run a specific test
```bash
pytest test_register.py::test_reg_013_duplicate_email_returns_conflict -v
```

### Run and stop on first failure
```bash
pytest -x
```

---

## Configuration

### Update test application IDs (`constants.py`)

The evaluate tests use `applicationReferenceId` values from your environment.
Update these in `constants.py`:

```python
TEST_APPLICATIONS = {
    "with_flags": "9f5e0791-88c0-4d80-b8af-a31452032651",  # App that triggers flags
    "clean": "<your-clean-app-uuid>",                        # App with no flags
}
```

### Use a `.env` file (optional)
If you want to manage secrets externally, install `python-dotenv` (already in requirements)
and create a `.env` file:

```env
BASE_URL=https://api-unified-portal-revamp.gamechange.dev
BANK_ID=9c5c6084-7df4-4041-8d8c-aa93a57bcf2b
APP_REF_ID_WITH_FLAGS=9f5e0791-88c0-4d80-b8af-a31452032651
```

Then load in `constants.py` by adding:
```python
from dotenv import load_dotenv
import os
load_dotenv()
BASE_URL = os.getenv("BASE_URL", "https://api-unified-portal-revamp.gamechange.dev")
```

---

## Test Strategy Notes

### How `auth_token` works
- `conftest.py` registers a fresh user (unique email per session) at the start of every test run.
- The Bearer token is reused for all `evaluate` and `flag` tests — no repeated logins.

### How flag tests work
- `test_compliance_flags.py` fetches the evaluate response **once per module** (fast).
- All flag assertions check the live response against the spec.
- If a flag code isn't in the response (data-dependent), the test **skips** with a message — it does not fail.
- Suppression tests skip if the flag is absent (suppression worked correctly).

### Regression tests
| Bug ID | Test | What it checks |
|--------|------|----------------|
| KP-1065 | `test_dis_007_regression_kp1065` | DIS-007 must not fire if SH in both TL and MoA |
| KP-1066 | `test_reg_106_doc_017_absent_when_bank_doc_uploaded` | DOC-017 must not appear when bank doc IS uploaded |
| KP-1067 | `test_reg_107_dis_007_absent_when_sh_in_both_tl_and_moa` | Same name in both docs should not trigger mismatch |

---

## Typical Output

```
test_register.py::test_reg_001_valid_registration_returns_success PASSED
test_register.py::test_reg_010_missing_email_returns_400          PASSED
test_register.py::test_reg_013_duplicate_email_returns_conflict   PASSED
...
test_cdv_evaluate.py::test_evl_001_missing_auth_header_returns_401  PASSED
test_cdv_evaluate.py::test_evl_020_response_has_flags_array         PASSED
test_cdv_evaluate.py::test_reg_101_summary_totals_are_consistent    PASSED
...
test_compliance_flags.py::test_doc_critical_flags_severity[DOC-001] PASSED
test_compliance_flags.py::test_dis_007_exception_type_manual        PASSED
test_compliance_flags.py::test_ent_004_exception_type_attach_only   SKIPPED (not in response)
```
