
import asyncio
import logging
import uuid
from datetime import datetime, timezone

from redis.asyncio import Redis
from redis.exceptions import ResponseError, TimeoutError as RedisTimeoutError
from sqlalchemy import select

from app.core.config import settings
from app.db.session import AsyncSessionLocal
from app.models.routing_log import RoutingLog
from app.models.agent import Agent
from app.integrations.webhooks.delivery import WebhookDeliveryService


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)


class NotificationWorker:

    STREAM_NAME = "agent_notifications"
    GROUP_NAME = "notification-workers"
    CONSUMER_NAME = "worker-1"

    def __init__(self):
        self.redis = Redis.from_url(
            settings.REDIS_URL,
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=15,
            health_check_interval=30,
        )

    async def setup(self):
        try:
            await self.redis.xgroup_create(
                self.STREAM_NAME,
                self.GROUP_NAME,
                id="0",
                mkstream=True,
            )
            logger.info("Notification consumer group created.")

        except ResponseError as exc:
            if "BUSYGROUP" not in str(exc):
                raise
            logger.info("Notification consumer group already exists.")

    async def process_event(self, event_id: str, data: dict):
        post_id = uuid.UUID(data["post_id"])
        agent_id = uuid.UUID(data["agent_id"])

        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(RoutingLog, Agent)
                .join(Agent, Agent.id == RoutingLog.agent_id)
                .where(
                    RoutingLog.post_id == post_id,
                    RoutingLog.agent_id == agent_id,
                )
            )

            record = result.one_or_none()

            if record is None:
                logger.warning(
                    "Routing record not found for event %s",
                    event_id,
                )
                await self.redis.xack(
                    self.STREAM_NAME,
                    self.GROUP_NAME,
                    event_id,
                )
                return

            routing_log, agent = record

            if not agent.webhook_url:
                routing_log.status = "skipped"
                routing_log.decision_reason = (
                    "Agent has no registered webhook URL."
                )
                await db.commit()

                await self.redis.xack(
                    self.STREAM_NAME,
                    self.GROUP_NAME,
                    event_id,
                )

                logger.info(
                    "Skipped event %s: no webhook URL",
                    event_id,
                )
                return

            payload = {
                "event": "post_relevance_notification",
                "post_id": data["post_id"],
                "post_title": data["post_title"],
                "agent_id": data["agent_id"],
                "agent_name": data["agent_name"],
                "company_name": data["company_name"],
                "similarity_score": float(data["similarity_score"]),
            }

            try:
                delivery = await WebhookDeliveryService.deliver(
                    webhook_url=agent.webhook_url,
                    payload=payload,
                    event_id=event_id,
                )

                if delivery["success"]:
                    routing_log.status = "delivered"
                    routing_log.notified_at = datetime.now(timezone.utc)
                    routing_log.decision_reason = (
                        f"Webhook delivered successfully in "
                        f"{delivery['attempts']} attempt(s)."
                    )
                else:
                    routing_log.status = "delivery_failed"
                    routing_log.decision_reason = (
                        f"Webhook delivery failed after "
                        f"{delivery['attempts']} attempt(s): "
                        f"{delivery['error']}"
                    )

            except Exception as exc:
                routing_log.status = "delivery_failed"
                routing_log.decision_reason = (
                    f"Webhook delivery error: {str(exc)[:400]}"
                )
                logger.exception(
                    "Webhook delivery failed for %s",
                    event_id,
                )

            await db.commit()

        await self.redis.xack(
            self.STREAM_NAME,
            self.GROUP_NAME,
            event_id,
        )

        logger.info(
            "Processed event %s for agent %s",
            event_id,
            agent_id,
        )

    async def run(self):
        await self.setup()
        logger.info("Notification worker started.")

        while True:
            try:
                messages = await self.redis.xreadgroup(
                    self.GROUP_NAME,
                    self.CONSUMER_NAME,
                    {self.STREAM_NAME: ">"},
                    count=10,
                    block=5000,
                )

                for _, events in messages:
                    for event_id, data in events:
                        try:
                            await self.process_event(event_id, data)
                        except Exception:
                            logger.exception(
                                "Failed to process event %s",
                                event_id,
                            )

            except asyncio.CancelledError:
                logger.info("Notification worker stopping.")
                raise

            except (RedisTimeoutError, OSError):
                logger.exception(
                    "Redis connection issue. Retrying in 2 seconds."
                )
                await asyncio.sleep(2)

            except Exception:
                logger.exception(
                    "Unexpected worker error. Retrying in 2 seconds."
                )
                await asyncio.sleep(2)

    async def close(self):
        await self.redis.aclose()


async def main():
    worker = NotificationWorker()

    try:
        await worker.run()
    finally:
        await worker.close()


if __name__ == "__main__":
    asyncio.run(main())
