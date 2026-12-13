
import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.comment import (
    CommentApprovalRequest,
    CommentGenerateRequest,
    CommentListResponse,
    CommentResponse,
)
from app.services.comment_service import CommentService


router = APIRouter(
    prefix="/posts",
    tags=["Comments"],
)


@router.post(
    "/{post_id}/comments/generate",
    response_model=CommentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def generate_comment_draft(
    post_id: uuid.UUID,
    request: CommentGenerateRequest,
    db: AsyncSession = Depends(get_db),
):
    """Generate an AI-powered comment draft for a post."""

    return await CommentService.generate_draft(
        db=db,
        post_id=post_id,
        agent_id=request.agent_id,
    )


@router.post(
    "/{post_id}/comments/{comment_id}/approve",
    response_model=CommentResponse,
    status_code=status.HTTP_200_OK,
)
async def approve_comment_draft(
    post_id: uuid.UUID,
    comment_id: uuid.UUID,
    request: CommentApprovalRequest,
    db: AsyncSession = Depends(get_db),
):
    """Approve a previously generated comment draft."""

    return await CommentService.approve_draft(
        db=db,
        post_id=post_id,
        comment_id=comment_id,
        agent_id=request.agent_id,
    )


@router.get(
    "/{post_id}/comments",
    response_model=CommentListResponse,
    status_code=status.HTTP_200_OK,
)
async def list_post_comments(
    post_id: uuid.UUID,
    limit: int = Query(
        default=20,
        ge=1,
        le=100,
        description="Maximum number of comments to return.",
    ),
    offset: int = Query(
        default=0,
        ge=0,
        description="Number of comments to skip.",
    ),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve paginated comments associated with a post."""

    return await CommentService.list_comments(
        db=db,
        post_id=post_id,
        limit=limit,
        offset=offset,
    )
