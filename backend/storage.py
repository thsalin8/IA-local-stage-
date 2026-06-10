import uuid
import aiofiles
from pathlib import Path
from fastapi import UploadFile, HTTPException
from backend.config import settings

ALLOWED_AUDIO_EXTENSIONS = {".mp3", ".wav", ".m4a", ".ogg", ".flac", ".webm", ".mp4"}
MAX_BYTES = settings.MAX_AUDIO_SIZE_MB * 1024 * 1024

async def save_audio(file: UploadFile, meeting_id: int) -> tuple[str, str]:
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_AUDIO_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Format non supporté : {', '.join(ALLOWED_AUDIO_EXTENSIONS)}")
    filename = f"{meeting_id}_{uuid.uuid4().hex}{ext}"
    dest = settings.STORAGE_DIR / "audio" / filename
    total = 0
    async with aiofiles.open(dest, "wb") as f:
        while chunk := await file.read(1024 * 1024):
            total += len(chunk)
            if total > MAX_BYTES:
                dest.unlink(missing_ok=True)
                raise HTTPException(status_code=413, detail=f"Fichier trop volumineux. Maximum : {settings.MAX_AUDIO_SIZE_MB} MB")
            await f.write(chunk)
    return str(dest), file.filename

def delete_audio(path: str):
    p = Path(path)
    if p.exists():
        p.unlink()

def get_transcription_path(meeting_id: int) -> Path:
    return settings.STORAGE_DIR / "transcriptions" / f"{meeting_id}.txt"

def get_export_path(meeting_id: int, fmt: str) -> Path:
    return settings.STORAGE_DIR / "exports" / f"{meeting_id}.{fmt}"
