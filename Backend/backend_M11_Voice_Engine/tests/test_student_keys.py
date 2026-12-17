"""What a student says is written down on their own Groq key."""

from __future__ import annotations

import io
import urllib.error

import pytest
from ai_core import student_keys

from backend_M11_Voice_Engine import asr


@pytest.fixture
def sent(monkeypatch):
    keys: list[str] = []

    def transport(url, body, headers, timeout):
        keys.append(headers["Authorization"].removeprefix("Bearer "))
        return {"text": "hello", "language": "english", "duration": 1.0}

    monkeypatch.setenv("GROQ_API_KEYS", "gsk_platform")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("STUDENT_KEYS", raising=False)
    monkeypatch.setattr(asr, "_ring", None)
    monkeypatch.setattr(
        student_keys,
        "_fetch",
        lambda who: student_keys.Lookup(key="gsk_asha" if who == "asha" else None),
    )
    asr.set_transport(transport)
    student_keys.forget()
    yield keys
    asr.set_transport(None)
    student_keys.forget()
    asr._ring = None


def test_the_speakers_own_key_is_used_and_not_remembered(sent):
    with student_keys.acting_for("asha"):
        asr.transcribe(b"audio")
    asr.transcribe(b"audio")
    assert sent == ["gsk_asha", "gsk_platform"]


def test_required_and_no_key_says_what_to_do(sent, monkeypatch):
    monkeypatch.setenv("STUDENT_KEYS", "required")
    with student_keys.acting_for("nobody"):
        assert asr.state()["available"] is False
        with pytest.raises(asr.AsrUnavailable, match="Settings"):
            asr.transcribe(b"audio")
    assert sent == []


def test_a_used_up_day_is_passed_on(sent, monkeypatch):
    noted: list[tuple[int, str]] = []

    def refuse(url, body, headers, timeout):
        raise urllib.error.HTTPError(url, 429, "x", {}, io.BytesIO(b"requests per day (RPD)"))

    asr.set_transport(refuse)
    monkeypatch.setattr(
        student_keys, "note_refusal", lambda status, detail, key: noted.append((status, key))
    )
    with student_keys.acting_for("asha"), pytest.raises(asr.AsrUnavailable):
        asr.transcribe(b"audio")
    assert noted == [(429, "gsk_asha")]
