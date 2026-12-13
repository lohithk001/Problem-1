import asyncio
import ipaddress
import json
import logging
import time
from urllib.parse import urlparse

import httpx

from app.core.config import settings
from app.integrations.webhooks.signature import generate_signature


logger = logging.getLogger(__name__)


class WebhookDeliveryService:

    @staticmethod
    def validate_webhook_url(url: str) -> None:
        """
        MVP safety policy: allow only local test endpoints.
        External destinations are blocked until SSRF protection
        is implemented.
        """
        parsed = urlparse(url)

        if parsed.scheme != "http":
            raise ValueError("Only HTTP local test endpoints are allowed.")

        if parsed.username or parsed.password:
            raise ValueError("Webhook URL credentials are not allowed.")

        hostname = parsed.hostname

        if not hostname:
            raise ValueError("Invalid webhook hostname.")

        allowed_hosts = {"localhost", "127.0.0.1", "::1"}

        if hostname not in allowed_hosts:
            raise ValueError("External webhook destinations are blocked.")

        if hostname != "localhost":
            address = ipaddress.ip_address(hostname)
            if not address.is_loopback:
                raise ValueError("Webhook destination must be loopback.")

    @staticmethod
    async def deliver(
        webhook_url: str,
        payload: dict,
        event_id: str,
    ) -> dict:

        WebhookDeliveryService.validate_webhook_url(webhook_url)

        timestamp = str(int(time.time()))

        signed_payload = {
            **payload,
            "event_id": event_id,
            "timestamp": timestamp,
        }

        body = json.dumps(
            signed_payload,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")

        signature = generate_signature(
            signed_payload,
            settings.WEBHOOK_SECRET,
        )

        headers = {
            "Content-Type": "application/json",
            "X-Webhook-Signature": signature,
            "X-Webhook-Timestamp": timestamp,
            "X-Webhook-Event-ID": event_id,
        }

        max_attempts = settings.WEBHOOK_MAX_RETRIES + 1

        async with httpx.AsyncClient(
            timeout=settings.WEBHOOK_TIMEOUT_SECONDS,
            follow_redirects=False,
        ) as client:

            for attempt in range(1, max_attempts + 1):
                try:
                    response = await client.post(
                        webhook_url,
                        content=body,
                        headers=headers,
                    )

                    if 200 <= response.status_code < 300:
                        logger.info(
                            "Webhook delivered. Event=%s Attempt=%s",
                            event_id,
                            attempt,
                        )

                        return {
                            "success": True,
                            "status_code": response.status_code,
                            "attempts": attempt,
                            "error": None,
                        }

                    error = (
                        f"HTTP {response.status_code}: "
                        f"{response.text[:300]}"
                    )

                    # Retry only server errors and rate limits.
                    if (
                        response.status_code < 500
                        and response.status_code != 429
                    ):
                        return {
                            "success": False,
                            "status_code": response.status_code,
                            "attempts": attempt,
                            "error": error,
                        }

                except (httpx.TimeoutException, httpx.RequestError) as exc:
                    error = str(exc)
                    logger.warning(
                        "Webhook attempt %s failed for event %s: %s",
                        attempt,
                        event_id,
                        error,
                    )

                if attempt < max_attempts:
                    await asyncio.sleep(2 ** (attempt - 1))

        return {
            "success": False,
            "status_code": None,
            "attempts": max_attempts,
            "error": error,
        }