import pytest

from app.services.transcriber import format_vtt_timestamp, transcribe_file


# This runs the same test 3 times with different params
@pytest.mark.parametrize(
    ("seconds", "expected"),
    [ pytest.param(0, "00:00:00.000", id="zero seconds"),  pytest.param(61.5, "00:01:01.500", id="minutes and rounded seconds"),  pytest.param(3661.042, "01:01:01.042", id="hours and milliseconds")],
)
def test_format_vtt_timestamp(seconds, expected):
    assert format_vtt_timestamp(seconds) == expected


def test_total_time_is_measured_per_call(fake_whisper, monkeypatch):
    video = fake_whisper / "clip.mp4"
    video.write_bytes(b"video")
    # pretend the server has been up for a long time
    monkeypatch.setattr("time.perf_counter", lambda: 1_000_000.0)

    result = transcribe_file(video, fake_whisper / "clip.vtt")

    assert result["metrics"]["total_time_seconds"] == 0
