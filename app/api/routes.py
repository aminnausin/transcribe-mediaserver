from fastapi import APIRouter
from fastapi.responses import FileResponse
from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parents[1]

router = APIRouter()

@router.get("/")
def index():
    return FileResponse(BASE_DIR / "public" / "index.html")

@router.get("/health")
async def health():
    return {"status": "ok"}

@router.get("/config")
def read_root():
    return {"Timeout": os.getenv("IDLE_TIMEOUT", "None")}
