
from redis.asyncio import Redis
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.agent import Agent
from app.models.post import Post
from app.models.routing_log import RoutingLog


class NotificationService:

    STREAM_NAME = "agent_notifications"

    @staticmethod
    async def dispatch_post_notifications(
        db: AsyncSession,
        post_id,
    ) -> dict:

        post = await db.get(Post, post_id)

        if post is None:
            raise ValueError("Post not found.")

        result = await db.execute(
            select(RoutingLog, Agent)
            .join(Agent, Agent.id == RoutingLog.agent_id)
            .where(
                RoutingLog.post_id == post_id,
                RoutingLog.status == "matched",
                Agent.is_active.is_(True),
            )
        )

        records = result.all()

        redis = Redis.from_url(
            settings.REDIS_URL,
            decode_responses=True,
        )

        queued = []

        try:
            for log, agent in records:

                event_id = await redis.xadd(
                    NotificationService.STREAM_NAME,
                    {
                        "post_id": str(post.id),
                        "post_title": post.title,
                        "agent_id": str(agent.id),
                        "agent_name": agent.name,
                        "company_name": agent.company_name,
                        "similarity_score": str(log.similarity_score),
                        "event_type": "post_relevance_notification",
                    },
                )

                log.status = "queued"
                queued.append({
                    "agent_id": str(agent.id),
                    "company_name": agent.company_name,
                    "event_id": event_id,
                })

            await db.commit()

        except Exception:
            await db.rollback()
            raise

        finally:
            await redis.aclose()

        return {
            "post_id": str(post.id),
            "queued_count": len(queued),
            "notifications": queued,
            "stream": NotificationService.STREAM_NAME,
        }
