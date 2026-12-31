from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import transcriber


@pytest.fixture
def client():
    return TestClient(app)


class FakeModel:
    """Fake Whisper Model"""

    def transcribe(self, _, **_kwargs):
        segments = [SimpleNamespace(start=0.0, end=1.5, text=" Hello ")]
        info = SimpleNamespace(language="en", language_probability=0.99)
        return iter(segments), info


@pytest.fixture
def fake_whisper(monkeypatch, tmp_path):
    # Replaces get_model on transcriber
    monkeypatch.setattr(transcriber, "get_model", lambda _: (FakeModel(), False))
    
    # Replaces local directories in transcriber with a temporary path
    monkeypatch.setattr(transcriber, "UPLOAD_DIR", tmp_path)
    monkeypatch.setattr(transcriber, "TRANSCRIPT_DIR", tmp_path)
    return tmp_path
