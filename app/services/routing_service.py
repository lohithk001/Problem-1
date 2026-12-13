
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.post import Post
from app.repositories.routing_repository import RoutingRepository


class RoutingService:

    SIMILARITY_THRESHOLD = 0.30

    @staticmethod
    async def find_matches(
        db: AsyncSession,
        post: Post,
        limit: int = 50,
    ) -> list[dict]:

        candidates = await RoutingRepository.find_relevant_agents(
            db=db,
            post=post,
            limit=limit,
        )

        await RoutingRepository.save_routing_decisions(
            db=db,
            post=post,
            candidates=candidates,
            threshold=RoutingService.SIMILARITY_THRESHOLD,
        )

        matches = []

        for agent, similarity in candidates:

            if similarity < RoutingService.SIMILARITY_THRESHOLD:
                continue

            matches.append({
                "agent_id": str(agent.id),
                "agent_name": agent.name,
                "company_name": agent.company_name,
                "industry": agent.industry,
                "similarity_score": round(similarity, 4),
            })

        return matches
