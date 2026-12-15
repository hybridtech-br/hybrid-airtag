"""Offline regression tests for security hardening."""

import importlib.util
import json
from pathlib import Path
from unittest.mock import Mock

import pytest

SPEC = importlib.util.spec_from_file_location(
    "hybrid_airtag_api",
    Path(__file__).resolve().parents[1] / "custom_components/hybrid_airtag/api.py",
)
assert SPEC is not None and SPEC.loader is not None
api = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(api)


def test_session_password_is_not_persisted():
    account = Mock()
    original = {"account": {"username": "lab@example.invalid", "password": "synthetic"}}
    account.to_json.return_value = original
    result = api.session_state(account)
    assert result["account"]["password"] is None
    assert result["account"]["username"] == "lab@example.invalid"


def test_duplicate_identifiers_rejected(monkeypatch):
    accessory = Mock()
    accessory.identifier = "LAB-001"
    accessory.name = "Lab"
    accessory.to_json.return_value = {}
    monkeypatch.setattr(api.FindMyAccessory, "from_json", lambda _: accessory)
    with pytest.raises(ValueError, match="duplicate_accessory_identifier"):
        api.parse_accessories(json.dumps([{}, {}]))


def test_distinct_identifiers_accepted(monkeypatch):
    def fake_accessory(item):
        accessory = Mock()
        accessory.identifier = item["identifier"]
        accessory.name = "Lab"
        accessory.to_json.return_value = item
        return accessory

    monkeypatch.setattr(api.FindMyAccessory, "from_json", fake_accessory)
    result = api.parse_accessories(
        json.dumps([{"identifier": "LAB-001"}, {"identifier": "LAB-002"}])
    )
    assert [item["identifier"] for item in result] == ["LAB-001", "LAB-002"]


def test_legacy_state_redaction_preserves_original():
    original = {
        "account": {"username": "lab@example.invalid", "password": "synthetic"},
        "session": {"token": "synthetic-token"},
    }
    result = api.redact_account_state(original)
    assert result["account"]["password"] is None
    assert original["account"]["password"] == "synthetic"
    assert result["session"] == original["session"]
    assert api.redact_account_state(result) == result


def test_session_redaction_does_not_mutate_account_state():
    account = Mock()
    original = {"account": {"password": "synthetic"}, "login": {"state": 3}}
    account.to_json.return_value = original
    result = api.session_state(account)
    assert result["account"]["password"] is None
    assert original["account"]["password"] == "synthetic"
    assert result["login"] == original["login"]
