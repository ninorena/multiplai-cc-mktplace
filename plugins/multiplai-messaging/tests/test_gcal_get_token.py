"""gcal get_token.py: it requests calendar.readonly and nothing else.

The real flow opens a browser, so InstalledAppFlow is replaced with a stub.
"""
from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path

import pytest

_GET_TOKEN = (Path(__file__).resolve().parent.parent
              / "skills" / "gcal" / "scripts" / "get_token.py")


@pytest.fixture
def get_token():
    spec = importlib.util.spec_from_file_location("gcal_get_token", _GET_TOKEN)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def flow_stub(monkeypatch):
    calls = {}

    class _Creds:
        refresh_token = "rt"
        scopes = None

    class _Flow:
        client_config = {"client_id": "cid", "client_secret": "csec"}

        @classmethod
        def from_client_secrets_file(cls, path, scopes):
            calls["scopes"] = list(scopes)
            return cls()

        def run_local_server(self, **_kw):
            creds = _Creds()
            creds.scopes = calls["scopes"]
            return creds

    flow_mod = types.ModuleType("google_auth_oauthlib.flow")
    flow_mod.InstalledAppFlow = _Flow
    monkeypatch.setitem(sys.modules, "google_auth_oauthlib",
                        types.ModuleType("google_auth_oauthlib"))
    monkeypatch.setitem(sys.modules, "google_auth_oauthlib.flow", flow_mod)
    return calls


def test_requests_calendar_readonly_alone(get_token, flow_stub, monkeypatch,
                                          tmp_path, capsys):
    secret = tmp_path / "client_secret.json"
    secret.write_text("{}")
    monkeypatch.setattr(sys, "argv", ["get_token.py", str(secret)])
    assert get_token.main() == 0
    assert flow_stub["scopes"] == [
        "https://www.googleapis.com/auth/calendar.readonly"]
    out = capsys.readouterr().out
    assert "GCAL_CLIENT_ID=cid" in out
    assert "GCAL_REFRESH_TOKEN=rt" in out
    assert "GMAIL_" not in out
