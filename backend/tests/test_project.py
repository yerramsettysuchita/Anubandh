import runpy
import sys

from fastapi.testclient import TestClient

from app.config import ROOT, Settings
from app.main import app
from app.smoke import expressive_languages


def test_health():
    assert TestClient(app).get("/health").json() == {"status": "ok"}


def test_no_private_terms_in_files_git_would_commit(monkeypatch):
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    check = runpy.run_path(str(ROOT / "scripts" / "check_confidential.py"))
    assert check["main"]([]) == 0


def test_smoke_skips_the_optional_model_when_not_configured():
    assert expressive_languages(Settings(_env_file=None, sarvam_tts_model_primary="")) == []
    assert expressive_languages(Settings(_env_file=None, sarvam_tts_model_primary="x"))
