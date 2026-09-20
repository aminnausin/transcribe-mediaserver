import asyncio
import os
import time

from fastapi import FastAPI

from contextlib import asynccontextmanager
from dotenv import load_dotenv

from app.api.routes import router
from app.config import settings
from app.services.whisper import get_model, unload_models
from app.services.logger import logger
from app.services.transcriber import router as transcriber_router

load_dotenv()

last_activity = time.monotonic()

@asynccontextmanager
async def lifespan(app: FastAPI):
    asyncio.create_task(idle_shutdown())
    get_model(settings.default_model)
    yield
    unload_models()

app = FastAPI(lifespan=lifespan)

@app.middleware("http")
async def track_activity(request, call_next):
    global last_activity

    last_activity = time.monotonic()
    logger.info( "Activity at %s", last_activity)
    return await call_next(request)


async def idle_shutdown():
    while True:
        await asyncio.sleep(5)
        timeSinceLastActivity = time.monotonic() - last_activity
        if timeSinceLastActivity >= settings.idle_timeout:
            logger.info( "No activity for %s seconds, shutting down...", settings.idle_timeout)
            os._exit(0)
        else:
            logger.info( "Server is active, last activity %.2f seconds ago", timeSinceLastActivity)
            
app.include_router(router)
app.include_router(transcriber_router)
