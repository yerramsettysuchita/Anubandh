import runpy
import sys

from fastapi.testclient import TestClient

from app.config import ROOT
from app.main import app


def test_health():
    assert TestClient(app).get("/health").json() == {"status": "ok"}


def test_no_private_terms_in_files_git_would_commit(monkeypatch):
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    check = runpy.run_path(str(ROOT / "scripts" / "check_confidential.py"))
    assert check["main"]([]) == 0
