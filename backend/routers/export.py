import json
import io
import zipfile
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_session
from ..models import Conversation

router = APIRouter(prefix="/api", tags=["export"])


@router.get("/export/{conv_id}")
async def export_single(
    conv_id: int,
    format: str = Query("json"),
    session: AsyncSession = Depends(get_session),
):
    from sqlalchemy import select
    q = select(Conversation).where(Conversation.id == conv_id)
    conv = (await session.execute(q)).scalar_one_or_none()
    if not conv:
        return {"error": {"code": "not_found", "message": "Conversation not found"}}

    messages = [
        {"role": m.role, "content": m.content, "seq": m.seq, "created_at": m.created_at.isoformat() if m.created_at else None}
        for m in conv.messages
    ]

    if format == "json":
        out = json.dumps({
            "title": conv.title,
            "platform": conv.platform,
            "messages": messages,
        }, indent=2, ensure_ascii=False, default=str)
        return StreamingResponse(
            io.BytesIO(out.encode("utf-8")),
            media_type="application/json",
            headers={"Content-Disposition": f"attachment; filename={conv.title[:30]}.json"},
        )

    elif format == "markdown":
        lines = [f"# {conv.title}", "", f"Platform: {conv.platform}", ""]
        for m in messages:
            lines.append(f"**{m['role']}** {m.get('created_at', '')}")
            lines.append("")
            lines.append(m["content"])
            lines.append("")
            lines.append("---")
            lines.append("")
        out = "\n".join(lines)
        return StreamingResponse(
            io.BytesIO(out.encode("utf-8")),
            media_type="text/markdown",
            headers={"Content-Disposition": f"attachment; filename={conv.title[:30]}.md"},
        )

    elif format == "html":
        parts = [
            f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>{conv.title}</title>",
            "<style>body{font-family:system-ui;max-width:800px;margin:0 auto;padding:20px}",
            ".user{color:#4f46e5}.assistant{color:#059669}.system{color:#d97706}",
            ".bubble{margin:8px 0;padding:12px;border-radius:12px;background:#f9fafb}",
            ".role{font-size:12px;margin-bottom:4px;font-weight:600}</style></head><body>",
            f"<h1>{conv.title}</h1><p>Platform: {conv.platform}</p>",
        ]
        for m in messages:
            parts.append(f"<div class='bubble'><div class='role {m['role']}'>{m['role']}</div><div>{m['content']}</div></div>")
        parts.append("</body></html>")
        out = "\n".join(parts)
        return StreamingResponse(
            io.BytesIO(out.encode("utf-8")),
            media_type="text/html",
            headers={"Content-Disposition": f"attachment; filename={conv.title[:30]}.html"},
        )

    return {"error": {"code": "invalid_format", "message": f"Unknown format: {format}"}}


@router.post("/export/batch")
async def export_batch(body: dict, session: AsyncSession = Depends(get_session)):
    ids = body.get("conversation_ids", [])
    fmt = body.get("format", "json")

    if len(ids) == 1:
        return await export_single(ids[0], fmt, session)

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for cid in ids:
            from sqlalchemy import select
            q = select(Conversation).where(Conversation.id == cid)
            conv = (await session.execute(q)).scalar_one_or_none()
            if not conv:
                continue
            messages = [
                {"role": m.role, "content": m.content, "seq": m.seq}
                for m in conv.messages
            ]
            content = json.dumps({
                "title": conv.title,
                "platform": conv.platform,
                "messages": messages,
            }, indent=2, ensure_ascii=False, default=str)
            zf.writestr(f"{conv.title[:30]}.json", content)

    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/zip",
        headers={"Content-Disposition": "attachment; filename=export.zip"},
    )
