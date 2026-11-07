import asyncio

from fastapi import FastAPI, Request

from contextlib import asynccontextmanager

from app.api.routes import router
from app.config import settings
from app.services.activity import idle_shutdown, track_activity
from app.services.whisper import get_model, unload_models
from app.services.transcriber import router as transcriber_router

from contextlib import asynccontextmanager
from threading import Thread
from fastapi import FastAPI

from app.services.worker import queue_worker

@asynccontextmanager
async def lifespan(_: FastAPI):
    get_model(settings.default_model)
    asyncio.create_task(idle_shutdown())
    worker_thread = Thread(target=queue_worker, daemon=True)
    worker_thread.start()
    yield
    unload_models()

app = FastAPI(lifespan=lifespan)

@app.middleware("http")
async def activity_tracking_middleware(request: Request, call_next):
    track_activity()
    return await call_next(request)

app.include_router(router)
app.include_router(transcriber_router)
