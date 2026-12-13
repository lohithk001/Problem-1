import asyncio
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.integrations.webhooks.delivery import WebhookDeliveryService


async def main():
    payload = {
        "event": "post_relevance_notification",
        "post_id": "post-123",
        "agent_id": "agent-456",
        "post_title": "Diwali Cashback Partnership",
    }

    result = await WebhookDeliveryService.deliver(
        webhook_url="http://localhost:9000/webhooks/test",
        payload=payload,
        event_id="test-event-001",
    )

    print("Delivery result:", result)


if __name__ == "__main__":
    asyncio.run(main())