import json
import time
import uuid
import httpx2 as httpx

from pathlib import Path
from urllib.parse import urlparse
from redis import Redis

from app.config import settings
from app.services.activity import busy
from app.services.transcriber import transcribe_file
from app.services.whisperModel import ModelName
from app.services.logger import logger

redis_client = Redis(host=settings.redis_host, port=settings.redis_port, password=settings.redis_password, db=0, decode_responses=True, protocol=2, socket_timeout=10, socket_connect_timeout=5)
QUEUE_KEY = "mediaserver_queues:transcribe-service"

UPLOAD_DIR = Path(settings.uploads_dir)
TRANSCRIPT_DIR = Path(settings.transcripts_dir)

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
TRANSCRIPT_DIR.mkdir(parents=True, exist_ok=True)

# the http version is better, this doesnt really work as a microservice
def queue_worker():
    logger.info("Queue worker started")

    while True:
        try:
            result = redis_client.brpop(QUEUE_KEY, timeout=5)

            if result is None:
                continue

            with busy():
                _, raw_payload = result
                job_data = json.loads(raw_payload)

                job_id = job_data.get("job_id")
                metadata_id = job_data.get("metadata_id")
                task_id = job_data.get("task_id")
                logger.info("Received job %s", job_id)
                from urllib.parse import urlsplit
                
                parsed = urlsplit(job_data.get("download_url"))
                app_url = parsed.scheme + "://" + parsed.netloc
                

                try:
                    result = process_job(job_data)

                    logger.info("Job %s completed with task id %s", job_id, task_id)

                    # TODO: POST result_payload to mediaserver
                    # authenticated result endpoint with api key
                    
                    payload = {
                        'task_id': task_id,
                        'metadata_id': metadata_id,
                        "vtt": result["vtt"],
                        "language": result["language"],
                        "language_probability": result["language_probability"],
                        "segment_count": result["segment_count"],
                    }
                    
                    key = settings.mediaserver_api_key

                    response = httpx.put(
                        f"{app_url}/api/internal/transcriptions/{metadata_id}/transcript",
                        json=payload,
                        headers={
                            "Authorization": f"Bearer {key}",
                            "Accept": "application/json",
                        },
                        timeout=30.0,
                    )
                    logger.error(
                        "Laravel callback response: status=%s location=%s body=%s",
                        response.status_code,
                        response.headers.get("location"),
                        response.text[:1000],
                    )
                    response.raise_for_status()

                except Exception as exc:
                    logger.exception("Job %s failed", job_id)

                    # TODO: POST job_id and error to mediaserver

        except Exception:
            logger.exception("Queue worker error")
            time.sleep(1)

def download_video(url: str, destination: Path) -> None:
    with httpx.stream(
        "GET",
        url,
        auth=httpx.BasicAuth(settings.download_username, settings.download_password),
        timeout=httpx.Timeout(60.0, read=None),
    ) as response:
        response.raise_for_status()

        with destination.open("wb") as output:
            for chunk in response.iter_bytes(chunk_size=1024 * 1024):
                output.write(chunk)


def process_job(job_data: dict) -> dict:
    job_id = str(uuid.UUID(job_data["job_id"])) # useless?
    download_url = job_data["download_url"]
    model = ModelName(job_data.get("model", ModelName.LARGE_V3.value))

    extension = Path(urlparse(download_url).path).suffix or ".mp4"

    video_path = UPLOAD_DIR / f"{job_id}{extension}"
    subtitle_path = TRANSCRIPT_DIR / f"{job_id}.vtt"

    try:
        logger.info("Downloading video for job %s", job_id)
        download_video(download_url, video_path)

        logger.info("Starting transcription job %s", job_id)

        result = transcribe_file(
            video_path=video_path,
            subtitle_path=subtitle_path,
            model=model,
        )

        return {
            "job_id": job_id,
            "status": "completed",
            **result,
        }

    finally:
        video_path.unlink(missing_ok=True)
