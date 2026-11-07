import asyncio
import os
import time
from contextlib import contextmanager
from threading import Lock

from app.config import settings
from app.services.logger import logger
from app.services.whisper import unload_models

_lock = Lock()
_busy = 0
_last_activity = time.monotonic()
_idle_handled = False # stops idle checks if models get unloaded

@contextmanager
def busy():
    global _busy, _idle_handled, _last_activity
    with _lock:
        _busy += 1
        _idle_handled = False
    try:
        yield
    finally:
        with _lock:
            _busy -= 1
            _last_activity = time.monotonic()
            
def _idle_check() -> None:
    global _idle_handled
    with _lock:  # new requests wait for unload to finish, then reloads lazily
        if _busy or _idle_handled:
            return
        
        timeSinceLastActivity = time.monotonic() - _last_activity
        if timeSinceLastActivity < settings.idle_timeout:
            logger.info( "Server is active, last activity %.2f seconds ago", timeSinceLastActivity)
            return

        if settings.idle_action == "exit":
            logger.info("Idle for %.0fs, exiting", timeSinceLastActivity)
            os._exit(0)

        logger.info("Idle for %.0fs, unloading models", timeSinceLastActivity)
        unload_models()
        _idle_handled = True
        
async def idle_watcher() -> None:
    if settings.idle_timeout <= 0:
        logger.info("Idle handling disabled")
        return
    logger.info("Auto %s in %s seconds", settings.idle_action, settings.idle_timeout)
    while True:
        await asyncio.sleep(5)
        await asyncio.to_thread(_idle_check)
