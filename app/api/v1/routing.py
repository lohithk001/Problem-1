
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.post import Post
from app.services.routing_service import RoutingService

router = APIRouter(prefix="/routing", tags=["Routing"])


@router.post("/{post_id}/match")
async def match_post(
    post_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    post = await db.get(Post, post_id)

    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found.",
        )

    if post.post_embedding is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Post embedding is missing.",
        )

    matches = await RoutingService.find_matches(
        db=db,
        post=post,
    )

    return {
        "post_id": str(post.id),
        "post_title": post.title,
        "total_matches": len(matches),
        "matches": matches,
    }
