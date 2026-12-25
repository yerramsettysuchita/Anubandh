import runpy
import sys

from fastapi.testclient import TestClient

from app.config import ROOT, Settings
from app.main import app
from app.smoke import expressive_languages, save_report


def test_health():
    assert TestClient(app).get("/health").json() == {"status": "ok"}


def test_no_private_terms_in_files_git_would_commit(monkeypatch):
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    check = runpy.run_path(str(ROOT / "scripts" / "check_confidential.py"))
    assert check["main"]([]) == 0


def test_smoke_skips_the_optional_model_when_not_configured():
    assert expressive_languages(Settings(_env_file=None, sarvam_tts_model_primary="")) == []
    assert expressive_languages(Settings(_env_file=None, sarvam_tts_model_primary="x"))


def test_a_new_smoke_report_keeps_the_credit_log(tmp_path):
    path = tmp_path / "usage.md"
    save_report(path, "first")
    assert path.read_text("utf-8") == "first\n"
    path.write_text("first\n\n## Credit log\n\n| row |\n", "utf-8")
    for _ in range(2):
        save_report(path, "second")
    assert path.read_text("utf-8") == "second\n\n## Credit log\n\n| row |\n"
