import asyncio

from fastapi import FastAPI, Request

from contextlib import asynccontextmanager

from app.config import settings
from app.api.routes import router
from app.services.activity import idle_watcher, busy
from app.services.whisper import unload_models
from app.services.transcriber import router as transcriber_router
from app.services.whisper import router as whisper_router

from contextlib import asynccontextmanager
from threading import Thread
from fastapi import FastAPI

from app.services.worker import queue_worker

@asynccontextmanager
async def lifespan(_: FastAPI):
    watcher = asyncio.create_task(idle_watcher())
    if settings.mediaserver_api_key: 
        worker_thread = Thread(target=queue_worker, daemon=True)
        worker_thread.start()
    yield
    watcher.cancel()
    unload_models()

app = FastAPI(lifespan=lifespan)

@app.middleware("http")
async def activity_tracking_middleware(request: Request, call_next):
    if request.url.path == "/health":
        return await call_next(request)
    with busy():
        return await call_next(request)
    
app.include_router(router)
app.include_router(transcriber_router)
app.include_router(whisper_router)
