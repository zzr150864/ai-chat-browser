import os
import uuid
from typing import Optional
from fastapi import APIRouter, Depends, File, Form, UploadFile, Body
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_session
from ..config import UPLOAD_DIR
from .. import schemas
from ..services import conversation_service as svc
from ..parsers import list_platforms

router = APIRouter(prefix="/api", tags=["import"])


@router.post("/import", response_model=schemas.ImportResult)
async def import_file(
    file: Optional[UploadFile] = File(None),
    url: Optional[str] = Form(None),
    platform: Optional[str] = Form(None),
    session: AsyncSession = Depends(get_session),
):
    # URL import
    if url:
        imported, skipped, errors = await svc.import_url(url, platform, session)
        return schemas.ImportResult(
            imported_count=imported,
            skipped_count=skipped,
            errors=errors,
        )

    # File import
    if not file:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="Provide either 'file' or 'url'")

    ext = os.path.splitext(file.filename or "upload.json")[1]
    save_path = UPLOAD_DIR / f"{uuid.uuid4().hex}{ext}"
    with open(save_path, "wb") as f:
        content = await file.read()
        f.write(content)

    imported, skipped, errors = await svc.import_file(
        str(save_path), file.filename or "unknown", platform, session
    )

    try:
        os.remove(save_path)
    except OSError:
        pass

    return schemas.ImportResult(
        imported_count=imported,
        skipped_count=skipped,
        errors=errors,
    )


@router.post("/import/url", response_model=schemas.ImportResult)
async def import_url(
    body: dict = Body(...),
    session: AsyncSession = Depends(get_session),
):
    url = body.get("url", "")
    platform = body.get("platform")
    if not url:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="url is required")

    imported, skipped, errors = await svc.import_url(url, platform, session)
    return schemas.ImportResult(
        imported_count=imported,
        skipped_count=skipped,
        errors=errors,
    )


@router.get("/import/platforms")
async def get_platforms():
    return schemas.APIResponse.ok({"platforms": list_platforms()})
