# transcribe-mediaserver

<p>
  <a href="https://github.com/aminnausin/transcribe-mediaserver/actions/workflows/ci-main.yml"><img src="https://img.shields.io/github/actions/workflow/status/aminnausin/transcribe-mediaserver/ci-main.yml?branch=main&label=CI&logo=githubactions&logoColor=white" alt="CI Status"></a>
  <a href="https://github.com/aminnausin/transcribe-mediaserver/releases/latest"><img src="https://img.shields.io/github/v/release/aminnausin/transcribe-mediaserver?logo=github&label=latest" alt="Latest Version"></a>
  <img src="https://img.shields.io/badge/python-3.12-white?logo=python&logoColor=white" alt="Python 3.12">
  <img src="https://img.shields.io/github/license/aminnausin/transcribe-mediaserver?color=purple" alt="License">
  <a href="https://hub.docker.com/r/aminnausin/transcribe"><img src="https://img.shields.io/docker/pulls/aminnausin/transcribe?label=pulls&color=white&logo=docker&logoColor=white" alt="Docker Pulls"></a>
  <img alt="Dynamic JSON Badge" src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fghcr-badge.elias.eu.org%2Fapi%2Faminnausin%2Ftranscribe-mediaserver%2Ftranscribe-mediaserver&query=downloadCount&logo=github&label=ghcr.io%20pulls&color=white&link=https%3A%2F%2Fgithub.com%2Faminnausin%2Ftranscribe-mediaserver%2Fpkgs%2Fcontainer%2Ftranscribe-mediaserver">
  <img src="https://repo-view-counter.nausin.me/?repo=aminnausin/transcribe-mediaserver&colour=F9322C&label=views" alt="Repo View Counter">
</p>

A self-hosted speech-to-text service that generates WebVTT subtitles for video, built for [MediaServer](https://github.com/aminnausin/mediaServer) with FastAPI and [faster-whisper](https://github.com/SYSTRAN/faster-whisper). It ships as CPU and GPU Docker images and deploys separately from the main app.

<p>
  <img src="docs/screenshot-form.png" alt="Upload form and transcription metrics" width="49%" align="top">
  <img src="docs/screenshot-result.png" alt="Video playing with generated subtitles" width="49%" align="top">
</p>
<p><sub>Clip: <i>Sprite Fright</i> © Blender Studio, CC BY 4.0</sub></p>

## Highlights

- **Efficient model handling:** models load on first use, are cached behind a lock, and unload after an idle period to free system and video memory. In-flight requests block unloading.
- **Runs on CPU or GPU:** the device and compute type are detected automatically and can be overridden.
- **Automated releases:** GitHub Actions runs tests, versions releases with release-please and publishes images to Docker Hub and GHCR, including multi-arch CPU images (`amd64` and `arm64`).
- **Tested and reproducible:** a pytest suite, a Docker smoke test on pull requests and hash-pinned dependencies.

**Stack:** Python 3.12, FastAPI, faster-whisper, Docker, GitHub Actions, uv

## Quick start

Create a `.env` file:

```env
WHISPER_DEVICE=auto
WHISPER_COMPUTE_TYPE=auto
IDLE_TIMEOUT=900
HF_HOME=/code/cache/huggingface
```

Create `docker-compose.yaml` (NVIDIA GPU):

```yaml
services:
  transcribe:
    image: aminnausin/transcribe:latest-gpu
    container_name: transcribe
    ports:
      - "8000:80"
    gpus: all
    environment:
      NVIDIA_VISIBLE_DEVICES: all
      NVIDIA_DRIVER_CAPABILITIES: compute,utility
    env_file:
      - .env
    volumes:
      - ./cache:/code/cache
      - ./data:/code/data
    restart: unless-stopped
```

For CPU only, use `aminnausin/transcribe:latest` and remove `gpus` and `environment`.

```bash
docker compose up -d
curl http://localhost:8000/health
```

A basic web UI is served at `http://localhost:8000`.

GPU images are `amd64` only. CPU images support `amd64` and `arm64`.

## API

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/` | Web UI |
| `GET` | `/health` | Health check |
| `GET` | `/whisper/status` | Device, compute type and loaded models |
| `POST` | `/transcribe/` | Upload a file and get subtitles |

```bash
curl -F "file=@video.mp4" "http://localhost:8000/transcribe/?model=turbo"
```

The response includes the subtitles in `vtt`, plus language and timing details.

Models: `tiny`, `base`, `small`, `medium`, `large-v1`, `large-v2`, `large-v3` (default), `turbo`. Transcription language is fixed to English, so speech in other languages may come out as a rough English translation.

> [!WARNING]
> The HTTP API has no authentication. Don't expose it to the public internet. Files uploaded through it are also kept in `cache/uploads` after a successful transcription.

## Optional: Redis queue worker

The HTTP API is the recommended way to run the service. This secondary worker reads queued jobs from MediaServer's Redis queue and sends the subtitles back by callback. It is off by default and starts only when `MEDIASERVER_API_KEY` is set, which also requires the `REDIS_*` and `DOWNLOAD_*` settings below. Failed jobs are logged but not reported back. The config must point to the same Redis server that MediaServer is using.

### MediaServer Config

> [!NOTE]
> Only needed for the optional queue worker.

MediaServer must have `TRANSCRIPTION_SERVICE_MODE` set to `redis` and `TRANSCRIPTION_SERVICE_KEY` set to the same value as `MEDIASERVER_API_KEY` to use Redis to process transcripts. (this is NOT recommended)

## Configuration

| Variable | Default | Description |
| --- | --- | --- |
| `WHISPER_DEVICE` | `auto` | `auto`, `cpu` or `cuda` |
| `WHISPER_COMPUTE_TYPE` | `auto` | `auto`, `int8`, `float16` (GPU only) or `float32` |
| `IDLE_TIMEOUT` | `30` | Seconds before the idle action. `0` disables it |
| `IDLE_ACTION` | `unload` | `unload` frees the models, `exit` stops the process |
| `HF_HOME` | `/models` in Docker | Model cache. Put it under `/code/cache` to persist downloads |
| `MEDIASERVER_API_KEY` | empty | Enables the queue worker and authenticates callbacks |
| `REDIS_HOST` | `127.0.0.1` | Redis host |
| `REDIS_PORT` | `6379` | Redis port |
| `REDIS_PASSWORD` | unset | Omit if Redis has no password |
| `DOWNLOAD_USERNAME` | empty | Basic auth user for video downloads |
| `DOWNLOAD_PASSWORD` | empty | Basic auth password for video downloads |

Set `TRANSCRIBE_SERVICE_URL` in MediaServer to this service's endpoint, such as `http://<host>:8000/transcribe/`. It is `http://127.0.0.1:8000/transcribe/` by default.

## Development

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync                 # add --group gpu for CUDA libraries
uv run fastapi dev
uv run pytest
```

Use node for quick and familiar commands:

```bash
npm run dev             # run uv dev
npm run start           # run in production mode
npm run test            # run tests
```

Build images locally:

```bash
npm run docker:build            # Windows (PowerShell) (CPU and GPU)
npm run docker:build-linux      # Linux, CPU
npm run docker:build-linux:gpu  # Linux, GPU
```

Regenerate `requirements.txt` files with `npm run export` after changing any deps.

## License

[AGPL-3.0](LICENSE)
