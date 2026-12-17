# QA test evidence and defect reports

## Scope
The local demo shop is a purpose-built test fixture, not a production website or a claim of testing Reliance Digital's current services. The historical live Selenium workflow is retained separately and skipped by default.

| Area | Positive coverage | Negative / boundary coverage |
| --- | --- | --- |
| Catalog | Four unique products, response shape, product details | Unknown product returns 404 |
| Search | Case-insensitive search, clearing input | No matching products |
| Filtering / sorting | Category, ascending and descending prices | Invalid category and sort return 400 |
| Cart | Add, quantity, remove, totals, empty cart | Duplicate and unknown products, invalid quantities, quantity 10 boundary |
| API payload | JSON response and correct HTTP status | Missing items, wrong types, malformed JSON |

## Historical defect QA-001 — False-positive invalid-login test
- Component: historical tests/test_script.py, pre-G02 commit 33937c5.
- Reproduction: inspect the final invalid-login scenario; its exception handler logs the error but does not fail the test. An exception in that scenario can therefore be swallowed.
- Expected: a failed assertion or exception must fail the test.
- Actual (source inspection): the handler logs/prints without a failing assertion.
- Severity: major for test reliability.
- Fix: explicit pytest.fail in the restored source, commit 90ca930.
- Verification: source-level inspection only; no live third-party validation claimed.

## Historical defect QA-002 — Unbounded manual OTP wait
- Component: historical workflow at commit 33937c5.
- Reproduction: inspect the manual OTP polling loop; it had no deadline.
- Expected: timeout if a user does not enter the OTP.
- Fix: explicit 180-second WebDriverWait in restored source, commit 90ca930.
- Verification: source-level inspection; live test intentionally not run.

## Evidence
Run python -m pytest -m "api or ui" with the reporting flags in README. The CI job publishes HTML and JUnit XML; the actual workflow result is the source of pass/fail evidence. Do not infer a passing run from this document.
