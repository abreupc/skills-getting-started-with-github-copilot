import copy
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# app.py lives in src/ and is not a package, so make it importable.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import app as app_module  # noqa: E402


@pytest.fixture
def client():
    return TestClient(app_module.app)


@pytest.fixture(autouse=True)
def reset_activities():
    # The app stores activities in a module-level dict, so restore it after each test.
    snapshot = copy.deepcopy(app_module.activities)
    yield
    app_module.activities.clear()
    app_module.activities.update(snapshot)
