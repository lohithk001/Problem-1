from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.agent_repository import AgentRepository
from app.repositories.post_repository import PostRepository
from app.schemas.post import PostCreate
from app.services.embedding_service import EmbeddingService


class PostService:

    @staticmethod
    async def create_post(
        db: AsyncSession,
        post_data: PostCreate,
    ):

        agent = await AgentRepository.get_by_id(
            db=db,
            agent_id=post_data.author_agent_id,
        )

        if agent is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Publishing agent not found.",
            )

        if not agent.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Inactive agents cannot publish posts.",
            )

        embedding = EmbeddingService.generate_post_embedding(
            title=post_data.title,
            content=post_data.content,
            category=post_data.category,
        )

        return await PostRepository.create(
            db=db,
            post_data=post_data,
            embedding=embedding,
        )