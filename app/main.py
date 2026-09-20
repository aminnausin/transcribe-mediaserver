import asyncio
import os
import time

from fastapi import FastAPI

from contextlib import asynccontextmanager
from dotenv import load_dotenv

from app.api.routes import router
from app.config import settings
from app.services.whisper import get_model

load_dotenv()

IDLE_TIMEOUT = int(os.getenv("IDLE_TIMEOUT", "5"))
last_activity = time.monotonic()

@asynccontextmanager
async def lifespan(app: FastAPI):
    asyncio.create_task(idle_shutdown())
    # Load faster_whisper models
    get_model(settings.default_model)
    yield
    # Unload faster_whisper models

app = FastAPI(lifespan=lifespan)

@app.middleware("http")
async def track_activity(request, call_next):
    global last_activity

    last_activity = time.monotonic()
    print('actvity', last_activity)
    return await call_next(request)


async def idle_shutdown():
    while True:
        await asyncio.sleep(5)
        timeSinceLastActivity = time.monotonic() - last_activity
        if timeSinceLastActivity >= IDLE_TIMEOUT:
            print(f"No activity for {IDLE_TIMEOUT}s, shutting down...")
            os._exit(0)
        else:
            print(f"Server is active, last activity {timeSinceLastActivity:.2f}s ago")
            
app.include_router(router)
