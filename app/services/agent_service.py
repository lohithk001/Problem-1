from sqlalchemy.ext.asyncio import AsyncSession

from app.models.agent import Agent
from app.repositories.agent_repository import AgentRepository
from app.schemas.agent import AgentCreate
from app.services.embedding_service import EmbeddingService


class AgentService:

    @staticmethod
    async def register_agent(
        db: AsyncSession,
        agent_data: AgentCreate,
    ) -> Agent:

        embedding = EmbeddingService.generate_agent_embedding(
            name=agent_data.name,
            company_name=agent_data.company_name,
            industry=agent_data.industry,
            description=agent_data.description,
            interests=agent_data.interests,
        )

        agent = await AgentRepository.create(
            db=db,
            agent_data=agent_data,
            embedding=embedding,
        )

        return agent