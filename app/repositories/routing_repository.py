
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.agent import Agent
from app.models.post import Post
from app.models.routing_log import RoutingLog


class RoutingRepository:

    @staticmethod
    async def find_relevant_agents(
        db: AsyncSession,
        post: Post,
        limit: int = 50,
    ) -> list[tuple[Agent, float]]:

        if post.post_embedding is None:
            return []

        distance = Agent.interest_embedding.cosine_distance(
            post.post_embedding
        )

        similarity = (1.0 - distance).label("similarity")

        query = (
            select(Agent, similarity)
            .where(
                Agent.is_active.is_(True),
                Agent.id != post.author_agent_id,
                Agent.interest_embedding.is_not(None),
            )
            .order_by(distance.asc())
            .limit(limit)
        )

        result = await db.execute(query)

        return [
            (agent, float(score))
            for agent, score in result.all()
        ]

    @staticmethod
    async def save_routing_decisions(
        db: AsyncSession,
        post: Post,
        candidates: list[tuple[Agent, float]],
        threshold: float,
    ) -> None:

        for agent, similarity in candidates:

            existing_result = await db.execute(
                select(RoutingLog).where(
                    RoutingLog.post_id == post.id,
                    RoutingLog.agent_id == agent.id,
                )
            )

            log = existing_result.scalar_one_or_none()

            is_match = similarity >= threshold

            if log is None:
                log = RoutingLog(
                    post_id=post.id,
                    agent_id=agent.id,
                    similarity_score=similarity,
                )
                db.add(log)

            log.similarity_score = similarity
            log.status = "matched" if is_match else "rejected"
            log.decision_reason = (
                "Passed semantic similarity threshold."
                if is_match
                else "Below semantic similarity threshold."
            )

        await db.commit()
