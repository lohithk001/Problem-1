from sqlalchemy.ext.asyncio import AsyncSession

from app.models.post import Post
from app.schemas.post import PostCreate


class PostRepository:

    @staticmethod
    async def create(
        db: AsyncSession,
        post_data: PostCreate,
        embedding: list[float],
    ) -> Post:

        post = Post(
            author_agent_id=post_data.author_agent_id,
            title=post_data.title,
            content=post_data.content,
            category=post_data.category,
            expires_at=post_data.expires_at,
            post_embedding=embedding,
        )

        db.add(post)

        await db.commit()
        await db.refresh(post)

        return post