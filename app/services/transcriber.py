

import time
import uuid

from pathlib import Path
from fastapi import APIRouter, File, HTTPException, UploadFile
from app.services.whisper import ModelName, get_model
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from faster_whisper import WhisperModel

from app.services.logger import logger

router = APIRouter(prefix="/transcribe", tags=["transcription"])

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
CACHE_DIR = BASE_DIR / "cache"
UPLOAD_DIR = CACHE_DIR / "uploads"
TRANSCRIPT_DIR = DATA_DIR / "transcripts"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
TRANSCRIPT_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/")
def transcribe(
    file: UploadFile = File(...),
    model: ModelName = ModelName.LARGE_V3,
):
    if not file.filename:
        raise HTTPException(400, "No filename provided")

    request_started = time.perf_counter()

    job_id = str(uuid.uuid4())
    extension = Path(file.filename).suffix or ".mp4"

    video_path = UPLOAD_DIR / f"{job_id}{extension}"
    subtitle_path = TRANSCRIPT_DIR / f"{job_id}.vtt"

    save_started = time.perf_counter()

    with video_path.open("wb") as output:
        while chunk := file.file.read(1024 * 1024):
            output.write(chunk)

    save_time = time.perf_counter() - save_started

    try:
        model_started = time.perf_counter()
        whisper_model, model_loaded = get_model(model)
        model_load_time = time.perf_counter() - model_started

        transcription_started = time.perf_counter()

        segments, info = whisper_model.transcribe(
            str(video_path),
            beam_size=5,
            vad_filter=True,
            condition_on_previous_text=False
        )

        # transcribe() returns a lazy generator, so this includes
        # the actual transcription work.
        segments = list(segments)

        transcription_time = time.perf_counter() - transcription_started

        vtt_started = time.perf_counter()
        vtt = generate_vtt(segments)
        subtitle_path.write_text(vtt, encoding="utf-8")

        vtt_time = time.perf_counter() - vtt_started
        total_time = time.perf_counter() - request_started

        logger.info(
            "Transcribed %s: %d segments in %.2fs",
            file.filename,
            len(segments),
            transcription_time,
        )

        return {
            "video_url": f"/media/{video_path.name}",
            "subtitle_url": f"/transcripts/{subtitle_path.name}",
            "language": info.language,
            "language_probability": info.language_probability,
            "segment_count": len(segments),
            "vtt": vtt,
            "metrics": {
                "file_size_bytes": video_path.stat().st_size,
                "save_time_seconds": round(save_time, 3),
                "model_load_time_seconds": round(model_load_time, 3),
                "model_loaded": model_loaded,
                "transcription_time_seconds": round(transcription_time, 3),
                "vtt_generation_time_seconds": round(vtt_time, 3),
                "total_time_seconds": round(total_time, 3),
            },
        }

    except Exception:
        logger.exception("Transcription failed for %s", file.filename)
        video_path.unlink(missing_ok=True)
        subtitle_path.unlink(missing_ok=True)
        raise HTTPException(500, "Transcription failed")





def format_vtt_timestamp(seconds: float) -> str:
    milliseconds = round(seconds * 1000)

    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    seconds, milliseconds = divmod(remainder, 1_000)

    return f"{hours:02d}:{minutes:02d}:{seconds:02d}.{milliseconds:03d}"


def generate_vtt(segments) -> str:
    lines = ["WEBVTT", ""]

    for index, segment in enumerate(segments, start=1):
        start = format_vtt_timestamp(segment.start)
        end = format_vtt_timestamp(segment.end)
        text = segment.text.strip()

        lines.extend([str(index), f"{start} --> {end}", text, ""])

    return "\n".join(lines)


router.mount("/media", StaticFiles(directory=UPLOAD_DIR), name="media")
router.mount("/transcripts", StaticFiles(directory=TRANSCRIPT_DIR), name="transcripts")

