from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)) -> dict[str, object]:
    db_ok = False
    pgvector_enabled = False

    try:
        await db.execute(text("SELECT 1"))
        db_ok = True
        result = await db.execute(
            text("SELECT EXISTS(SELECT 1 FROM pg_extension WHERE extname = 'vector')")
        )
        pgvector_enabled = bool(result.scalar())
    except Exception:
        db_ok = False

    return {
        "status": "ok" if db_ok and pgvector_enabled else "degraded",
        "database": db_ok,
        "pgvector": pgvector_enabled,
    }
