# QA Automation Portfolio — Selenium, PyTest and REST APIs

A reproducible software-testing portfolio with independent UI and API tests against a deterministic local e-commerce fixture. The original Reliance Digital live workflow is preserved as historical work; the default suite does not contact the third-party site, use credentials or place orders.

## What the portfolio demonstrates

- Selenium WebDriver, Page Object Model, explicit waits and independent browser fixtures
- PyTest fixtures, parametrization, boundary and negative scenarios
- REST API testing: HTTP status, JSON contract, business rules and malformed input
- GitHub Actions, JUnit XML and self-contained HTML test evidence
- Source-based defect reports and clear test scope

## Run locally

Requirements: Python 3.11, Google Chrome and internet access for dependency installation and Selenium Manager's initial driver resolution (or provide a compatible driver locally).

Clone and enter the repository:

    git clone https://github.com/sumannaidur/Automation-Testing.git
    cd Automation-Testing
    python -m venv .venv

Activate the virtual environment (Windows PowerShell: .\.venv\Scripts\Activate.ps1; Linux/macOS: source .venv/bin/activate), then:

    python -m pip install -r requirements.txt
    python -m pytest -m "api or ui"

API tests only (no Chrome needed):

    python -m pytest -m api

Browser tests only:

    python -m pytest -m ui

For an HTML and JUnit report:

    python -c "from pathlib import Path; Path('reports').mkdir(exist_ok=True)"
    python -m pytest -m "api or ui" --html=reports/report.html --self-contained-html --junitxml=reports/junit.xml

Optional environment variables: QA_CHROME_BINARY and QA_CHROMEDRIVER can point to an installed browser and matching driver. The test HTTP server binds to 127.0.0.1 on an available port and stops automatically. To explore the fixture manually, run python demo_shop.py and visit http://127.0.0.1:8000.

## Layout

- demo_shop.py — local application and HTTP API fixture
- pages/shop_page.py — Page Object Model
- tests/conftest.py — local server and browser setup/teardown
- tests/test_shop_ui.py — independent UI scenarios
- tests/test_shop_api.py — HTTP contract and negative/boundary tests
- tests/test_script.py — historical live workflow, disabled by default
- docs/test-evidence.md — test coverage and source-based defect reports
- .github/workflows/qa.yml — CI workflow and downloadable reports

## CI evidence

Open the repository's Actions tab and select the QA portfolio tests workflow. The job runs only the local suite and publishes the qa-test-reports artifact. Read the actual run status and reports; a README is not proof that a test passed.

## Historical live project

The original Selenium workflow explored login, search, delivery location, cart, wishlist, filters, sorting and account operations on Reliance Digital. It is not part of the reproducible CI suite. It was not revalidated against the live service after security remediation. Never execute it without explicit authorization and a dedicated test account; see SECURITY.md. No OTP or personal data is required by the local suite.
