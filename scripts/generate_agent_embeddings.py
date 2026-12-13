import asyncio
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import select

from app.db.session import AsyncSessionLocal, engine
from app.models.agent import Agent
from app.services.embedding_service import EmbeddingService


async def generate_agent_embeddings():
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(Agent).where(
                Agent.interest_embedding.is_(None)
            )
        )

        agents = result.scalars().all()

        print(f"Agents requiring embeddings: {len(agents)}")

        for agent in agents:
            embedding = EmbeddingService.generate_agent_embedding(
                name=agent.name,
                company_name=agent.company_name,
                industry=agent.industry,
                description=agent.description,
                interests=agent.interests,
            )

            agent.interest_embedding = embedding

            print(f"Generated embedding: {agent.name}")

        await db.commit()

        print("Agent embedding generation completed!")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(generate_agent_embeddings())