import os
import gc
import sys
import threading
import ctranslate2

from fastapi import APIRouter
from faster_whisper import WhisperModel
from pathlib import Path

from app.config import settings
from app.services.logger import logger
from app.services.whisperModel import ModelName

router = APIRouter(prefix="/whisper", tags=["whisper"])

# Device Detection
device = settings.whisper_device
compute_type = settings.whisper_compute_type

cuda_available = ctranslate2.get_cuda_device_count() > 0

if device == "auto":
    device = "cuda" if cuda_available else "cpu"

if device == "cuda" and not cuda_available:
    raise RuntimeError(
        "WHISPER_DEVICE=cuda but no CUDA devices are available"
    )

if compute_type == "auto":
    compute_type = "float16" if device == "cuda" else "int8"

if device == "cpu" and compute_type == "float16":
    raise ValueError("WHISPER_COMPUTE_TYPE=float16 is not supported on CPU")
    
logger.info(
    "\n\nWhisper backend: device=%s, compute_type=%s\n",
    device,
    compute_type,
)


# Windows-only CUDA DLLs
if sys.platform == "win32":
    BASE_DIR = Path(__file__).resolve().parents[1]
    CUDA_DIR = BASE_DIR / "cuda"

    if not CUDA_DIR.is_dir():
        logger.warning("CUDA directory not found: %s", CUDA_DIR)
    else:
        os.environ["PATH"] = str(CUDA_DIR) + os.pathsep + os.environ.get("PATH", "")

# Cache loaded models so they aren't loaded for every request
# Guarded by a lock so two concurrent requests for the same model don't both trigger
models: dict[str, WhisperModel] = {}
models_lock = threading.Lock()


def get_model(model_name: ModelName) -> tuple[WhisperModel, bool]:
    model_key = model_name.value

    with models_lock:
        if model_key in models:
            return models[model_key], False

        logger.info("Loading model %s", model_key)
        models[model_key] = WhisperModel(
            model_key,
            device=device,
            compute_type=compute_type,
        )

        return models[model_key], True
    
def unload_models():
    with models_lock:
        logger.info("Unloading %d models", len(models))
        models.clear()

    gc.collect()
    
    
@router.get("/status")
def status():
    return {
        'device': device,
        'compute_type': compute_type,
        'loaded_models': list(models.keys())
    }
