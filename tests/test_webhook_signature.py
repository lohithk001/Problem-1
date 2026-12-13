from app.integrations.webhooks.signature import (
    generate_signature,
    verify_signature,
)


SECRET = "test_webhook_secret_123"

SAMPLE_PAYLOAD = {
    "event": "post.created",
    "post_id": "12345",
    "agent_id": "67890",
    "content": "Diwali cashback offer",
}


def test_signature_generation_is_consistent():
    signature_1 = generate_signature(SAMPLE_PAYLOAD, SECRET)
    signature_2 = generate_signature(SAMPLE_PAYLOAD, SECRET)

    assert signature_1 == signature_2
    assert signature_1.startswith("sha256=")


def test_valid_signature_is_accepted():
    signature = generate_signature(SAMPLE_PAYLOAD, SECRET)

    assert verify_signature(
        SAMPLE_PAYLOAD,
        SECRET,
        signature,
    ) is True


def test_modified_payload_is_rejected():
    signature = generate_signature(SAMPLE_PAYLOAD, SECRET)

    modified_payload = {
        **SAMPLE_PAYLOAD,
        "content": "Modified malicious content",
    }

    assert verify_signature(
        modified_payload,
        SECRET,
        signature,
    ) is False


def test_incorrect_signature_is_rejected():
    assert verify_signature(
        SAMPLE_PAYLOAD,
        SECRET,
        "sha256=invalid_signature",
    ) is False


def test_incorrect_secret_is_rejected():
    signature = generate_signature(SAMPLE_PAYLOAD, SECRET)

    assert verify_signature(
        SAMPLE_PAYLOAD,
        "wrong_secret",
        signature,
    ) is False


def test_payload_key_order_does_not_change_signature():
    reordered_payload = {
        "content": SAMPLE_PAYLOAD["content"],
        "agent_id": SAMPLE_PAYLOAD["agent_id"],
        "event": SAMPLE_PAYLOAD["event"],
        "post_id": SAMPLE_PAYLOAD["post_id"],
    }

    original_signature = generate_signature(SAMPLE_PAYLOAD, SECRET)
    reordered_signature = generate_signature(reordered_payload, SECRET)

    assert original_signature == reordered_signature