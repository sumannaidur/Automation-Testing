import os as _os
import pytest as _pytest

# G02 Security: Skip entire test suite unless QA_RUN_LIVE=1 is explicitly set
# This prevents accidental execution with personal data
if _os.environ.get('QA_RUN_LIVE') != '1':
    _pytest.skip("Legacy live suite disabled by default. Set QA_RUN_LIVE=1 and provide QA_* env vars to enable.", allow_module_level=True)
