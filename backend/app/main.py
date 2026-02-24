import os
import re
import time
from io import BytesIO
from threading import Lock
from typing import Dict, List

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from PIL import Image, UnidentifiedImageError
from pillow_heif import register_heif_opener

MAX_FILE_SIZE_BYTES = 20 * 1024 * 1024
RATE_LIMIT_REQUESTS = 30
RATE_LIMIT_WINDOW_SECONDS = 60

ALLOWED_JPG_EXTENSIONS = {".jpg", ".jpeg"}
ALLOWED_JPG_MIME_TYPES = {"image/jpeg", "image/jpg"}
ALLOWED_HEIC_EXTENSIONS = {".heic", ".heif"}
ALLOWED_HEIC_MIME_TYPES = {"image/heic", "image/heif", "image/heic-sequence", "image/heif-sequence"}

SAFE_FILENAME_PATTERN = re.compile(r"[^a-zA-Z0-9._-]")

app = FastAPI(title="Photo Converter API", version="1.0.0")
register_heif_opener()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=False,
    allow_methods=["POST", "GET", "OPTIONS"],
    allow_headers=["*"],
)

_rate_limit_store: Dict[str, List[float]] = {}
_rate_limit_lock = Lock()


def sanitize_filename(filename: str) -> str:
    base = os.path.basename(filename or "file")
    safe = SAFE_FILENAME_PATTERN.sub("_", base)
    return safe or "file"


def extension_of(filename: str) -> str:
    return os.path.splitext(filename)[1].lower()


def check_rate_limit(client_ip: str) -> None:
    now = time.time()
    window_start = now - RATE_LIMIT_WINDOW_SECONDS

    with _rate_limit_lock:
        history = _rate_limit_store.get(client_ip, [])
        history = [ts for ts in history if ts >= window_start]
        if len(history) >= RATE_LIMIT_REQUESTS:
            raise HTTPException(status_code=429, detail="Rate limit exceeded. Please try again later.")
        history.append(now)
        _rate_limit_store[client_ip] = history


async def read_and_validate_size(file: UploadFile) -> bytes:
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(data) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="File too large. Maximum size is 20MB.")
    return data


def validate_file_type(filename: str, content_type: str, allowed_exts: set, allowed_mime: set) -> None:
    ext = extension_of(filename)
    if ext not in allowed_exts:
        raise HTTPException(status_code=400, detail="Unsupported file extension.")
    if content_type not in allowed_mime:
        raise HTTPException(status_code=400, detail="Unsupported MIME type.")


def build_download_headers(filename: str) -> Dict[str, str]:
    return {"Content-Disposition": f'attachment; filename="{filename}"'}


def convert_heic_to_png_bytes(file_bytes: bytes) -> bytes:
    try:
        with Image.open(BytesIO(file_bytes)) as img:
            output = BytesIO()
            img.save(output, format="PNG")
            return output.getvalue()
    except (UnidentifiedImageError, OSError):
        raise HTTPException(status_code=400, detail="Invalid or corrupted HEIC file.")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/convert/jpg-to-img")
async def convert_jpg_to_img(request: Request, file: UploadFile = File(...)) -> Response:
    client_ip = request.client.host if request.client else "unknown"
    check_rate_limit(client_ip)

    safe_name = sanitize_filename(file.filename or "image.jpg")
    validate_file_type(safe_name, (file.content_type or "").lower(), ALLOWED_JPG_EXTENSIONS, ALLOWED_JPG_MIME_TYPES)

    file_bytes = await read_and_validate_size(file)
    target_name = f"{os.path.splitext(safe_name)[0]}.img"
    return Response(
        content=file_bytes,
        media_type="application/octet-stream",
        headers=build_download_headers(target_name),
    )


@app.post("/api/convert/heic-to-png")
async def convert_heic_to_png(request: Request, file: UploadFile = File(...)) -> Response:
    client_ip = request.client.host if request.client else "unknown"
    check_rate_limit(client_ip)

    safe_name = sanitize_filename(file.filename or "image.heic")
    validate_file_type(safe_name, (file.content_type or "").lower(), ALLOWED_HEIC_EXTENSIONS, ALLOWED_HEIC_MIME_TYPES)

    file_bytes = await read_and_validate_size(file)
    png_bytes = convert_heic_to_png_bytes(file_bytes)

    target_name = f"{os.path.splitext(safe_name)[0]}.png"
    return Response(
        content=png_bytes,
        media_type="image/png",
        headers=build_download_headers(target_name),
    )
