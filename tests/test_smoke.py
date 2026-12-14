"""Smoke tests: the project boots and the engine stays free of Django."""

import subprocess
import sys

import pytest
from django.test import Client


@pytest.mark.django_db
def test_admin_login_page_loads(client: Client) -> None:
    response = client.get("/admin/login/")
    assert response.status_code == 200


def test_engine_does_not_import_django() -> None:
    # Run in a fresh interpreter so Django loaded by pytest-django does not mask the check.
    code = "import sys, scheduling.engine; assert 'django' not in sys.modules"
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
