import pytest

from app.services import transcriber

def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

@pytest.mark.usefixtures("fake_whisper")
def test_transcribe_returns_vtt(client):
    response = client.post("/transcribe/", files={"file": ("clip.mp4", b"video")})

    assert response.status_code == 200
    
    body = response.json()
    
    assert body["segment_count"] == 1
    assert "00:00:00.000 --> 00:00:01.500\nHello" in body["vtt"]


def test_failed_transcription_cleans_up(client, fake_whisper, monkeypatch):
    def broken(_):
        raise RuntimeError("boom")

    monkeypatch.setattr(transcriber, "get_model", broken)

    response = client.post("/transcribe/", files={"file": ("clip.mp4", b"video")})

    assert response.status_code == 500
    assert list(fake_whisper.iterdir()) == []


def test_unknown_model_is_rejected(client):
    response = client.post("/transcribe/?model=huge", files={"file": ("clip.mp4", b"video")})

    assert response.status_code == 422
