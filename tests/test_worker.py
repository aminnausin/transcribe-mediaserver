import uuid

from app.services import worker

def test_process_job_deletes_the_download(monkeypatch, tmp_path):
    monkeypatch.setattr(worker, "UPLOAD_DIR", tmp_path)
    monkeypatch.setattr(worker, "download_video", lambda _, dest: dest.write_bytes(b"video"))
    monkeypatch.setattr(worker, "transcribe_file", lambda **_: {"vtt": "WEBVTT"})

    result = worker.process_job(
        {"job_id": str(uuid.uuid4()), "download_url": "http://example.test/a.mkv"}
    )

    assert result["status"] == "completed"
    assert list(tmp_path.iterdir()) == []
