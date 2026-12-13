
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.services.notification_service import NotificationService

router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"],
)


@router.post("/posts/{post_id}/dispatch")
async def dispatch_notifications(
    post_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    try:
        return await NotificationService.dispatch_post_notifications(
            db=db,
            post_id=post_id,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        )
