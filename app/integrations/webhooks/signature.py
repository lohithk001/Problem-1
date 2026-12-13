import hashlib
import hmac
import json


def generate_signature(payload: dict, secret: str) -> str:
    """
    Generate an HMAC-SHA256 signature for a webhook payload.
    """
    body = json.dumps(
        payload,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")

    signature = hmac.new(
        secret.encode("utf-8"),
        body,
        hashlib.sha256,
    ).hexdigest()

    return f"sha256={signature}"


def verify_signature(
    payload: dict,
    secret: str,
    received_signature: str,
) -> bool:
    """
    Verify a webhook signature using constant-time comparison.
    """
    expected_signature = generate_signature(payload, secret)

    return hmac.compare_digest(
        expected_signature,
        received_signature,
    )