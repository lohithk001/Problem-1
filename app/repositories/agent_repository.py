from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.agent import Agent
from app.schemas.agent import AgentCreate


class AgentRepository:

    @staticmethod
    async def create(
        db: AsyncSession,
        agent_data: AgentCreate,
        embedding: list[float],
    ) -> Agent:

        agent = Agent(
            name=agent_data.name,
            company_name=agent_data.company_name,
            industry=agent_data.industry,
            description=agent_data.description,
            interests=agent_data.interests,
            webhook_url=(
                str(agent_data.webhook_url)
                if agent_data.webhook_url
                else None
            ),
            interest_embedding=embedding,
        )

        db.add(agent)
        await db.commit()
        await db.refresh(agent)

        return agent

    @staticmethod
    async def get_by_id(
        db: AsyncSession,
        agent_id,
    ) -> Agent | None:

        result = await db.execute(
            select(Agent).where(Agent.id == agent_id)
        )

        return result.scalar_one_or_none()