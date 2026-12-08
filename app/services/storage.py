import uuid
from pathlib import Path

import aiofiles

from app.core.config import get_settings
from app.core.exceptions import ValidationAppError


async def save_upload(file_bytes: bytes, filename: str, *, subdir: str) -> str:
    settings = get_settings()
    if len(file_bytes) > settings.max_upload_bytes:
        raise ValidationAppError("File exceeds maximum upload size", code="file_too_large")

    safe_name = "".join(c for c in filename if c.isalnum() or c in "._-") or "upload"
    ext = Path(safe_name).suffix.lower()
    allowed = {".pdf", ".jpg", ".jpeg", ".png", ".webp"}
    if ext not in allowed:
        raise ValidationAppError(f"File type not allowed. Use: {', '.join(sorted(allowed))}")

    base = Path(settings.upload_dir) / subdir
    base.mkdir(parents=True, exist_ok=True)
    stored_name = f"{uuid.uuid4().hex}{ext}"
    path = base / stored_name
    async with aiofiles.open(path, "wb") as f:
        await f.write(file_bytes)
    return str(path.relative_to(settings.upload_dir))