# Security and test scope

The default QA suite runs only against a loopback (127.0.0.1) demo application and requires no accounts, cookies, API keys or personal data.

The historical live Selenium workflow is retained for reference. It is disabled unless QA_RUN_LIVE=1 and all required environment variables are present. It changes account state and has not been revalidated against the production website. Do not run it without explicit authorization and a disposable test account. Never use an existing customer account, real address or stored OTP.

The historical script reads QA_MOBILE_NUMBER, QA_PIN_CODE, QA_ADDRESS_FIRST_NAME, QA_ADDRESS_LAST_NAME, QA_ADDRESS_LINE1, QA_ADDRESS_LINE2 and QA_ADDRESS_LANDMARK from process environment variables. It does not automatically load a .env file. Enter the OTP manually only if authorized. Use a unique synthetic test address and inspect selectors before any live execution.

Current configuration was sanitized and ignore rules cover local configs, secrets, logs and reports. Prior Git commits may still contain personal information. Removal from the current branch is not a history purge. Coordinate historical remediation and credential rotation with affected parties and GitHub Support. Do not commit replacement credentials or personal information.
