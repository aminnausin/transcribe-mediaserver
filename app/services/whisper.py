import threading
import gc

from faster_whisper import WhisperModel
from enum import Enum

from app.services.logger import logger

class ModelName(str, Enum):
    TINY = "tiny"
    BASE = "base"
    SMALL = "small"
    MEDIUM = "medium"
    LARGE_V1 = "large-v1"
    LARGE_V2 = "large-v2"
    LARGE_V3 = "large-v3"
    TURBO = "turbo"


# Cache loaded models so they aren't loaded for every request.
# Guarded by a lock so two concurrent requests for the same
# not-yet-cached model don't both trigger a load.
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
            device="cuda",
            compute_type="int8_float16",
        )

        return models[model_key], True
    
def unload_models():
    with models_lock:
        logger.info("Unloading %d models", len(models))
        models.clear()

    gc.collect()
