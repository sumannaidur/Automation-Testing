# Security Policy

## Overview

This repository contains automated testing scripts for Reliance Digital website.
Security remediation (G02) has been applied to remove personal data from source code.

## Live Testing (Opt-In)

Live testing against the production website is **disabled by default**. To enable it, set the following environment variables:

```
QA_RUN_LIVE=1
QA_MOBILE_NUMBER=your_test_account_mobile
QA_PIN_CODE=your_test_account_pin
QA_ADDRESS_LINE1=your_test_address
QA_ADDRESS_CITY=your_test_city
QA_ADDRESS_STATE=your_test_state
QA_ADDRESS_COUNTRY=your_test_country
QA_ADDRESS_ZIPCODE=your_test_zipcode
```

**Never use real personal data in test scripts.** Use a dedicated test account.

## Configuration

The `config/config.json` file has been sanitized:
- OTP field removed
- MOBILE_NUMBER and PIN_CODE blanked
- Personal data must be provided via environment variables, not committed to the repository

## Environment Variables

Create a `.env` file (gitignored) with the following variables:

| Variable | Description |
|----------|-------------|
| QA_RUN_LIVE | Set to 1 to enable live testing |
| QA_MOBILE_NUMBER | Test account mobile number |
| QA_PIN_CODE | Test account PIN |
| QA_ADDRESS_LINE1 | Test address line 1 |
| QA_ADDRESS_CITY | Test address city |
| QA_ADDRESS_STATE | Test address state |
| QA_ADDRESS_COUNTRY | Test address country |
| QA_ADDRESS_ZIPCODE | Test address zip code |

## Limitations

The legacy test suite (`tests/test_script.py`) contains hardcoded test logic that
requires a live browser session. The address deletion flow has been scoped to only
delete addresses matching a unique test card identifier, never the first arbitrary
address in the list.

If the address flow cannot be safely modified, the legacy live suite should be
explicitly skipped by not setting QA_RUN_LIVE=1.

## History Warning

**Git history has NOT been purged.** Previous commits may still contain personal
data (phone numbers, addresses, PIN codes). If this repository is made public or
shared, consider:
1. Using `git filter-branch` or `BFG Repo Cleaner` to remove sensitive data from history
2. Creating a fresh repository without the sensitive history
3. Reviewing all commits before sharing

## Files Ignored

The `.gitignore` file excludes:
- `.env` files
- `logs/` directory
- `*.log` files
- `config/local.json`
- Test reports and artifacts
