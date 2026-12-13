import pytest

from app.integrations.webhooks.delivery import WebhookDeliveryService


def test_localhost_webhook_url_is_allowed():
    WebhookDeliveryService.validate_webhook_url(
        "http://localhost:9000/webhooks/test"
    )


def test_ipv4_loopback_webhook_url_is_allowed():
    WebhookDeliveryService.validate_webhook_url(
        "http://127.0.0.1:9000/webhooks/test"
    )


def test_external_webhook_url_is_rejected():
    with pytest.raises(ValueError, match="External webhook destinations"):
        WebhookDeliveryService.validate_webhook_url(
            "http://example.com/webhook"
        )


def test_https_webhook_url_is_rejected():
    with pytest.raises(ValueError, match="Only HTTP local test endpoints"):
        WebhookDeliveryService.validate_webhook_url(
            "https://localhost:9000/webhooks/test"
        )


def test_webhook_url_with_credentials_is_rejected():
    with pytest.raises(ValueError, match="credentials are not allowed"):
        WebhookDeliveryService.validate_webhook_url(
            "http://user:password@localhost:9000/webhooks/test"
        )


def test_invalid_webhook_hostname_is_rejected():
    with pytest.raises(ValueError, match="Invalid webhook hostname"):
        WebhookDeliveryService.validate_webhook_url(
            "http:///webhooks/test"
        )