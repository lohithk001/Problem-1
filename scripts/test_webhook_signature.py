import sys
from pathlib import Path

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.integrations.webhooks.signature import (
    generate_signature,
    verify_signature,
)

payload = {
    "event": "post_relevance_notification",
    "post_id": "post-123",
    "agent_id": "agent-456",
}

secret = "local-development-secret"

signature = generate_signature(payload, secret)

print("Generated signature:", signature)

assert verify_signature(payload, secret, signature)
print("Valid signature: PASS")

assert not verify_signature(
    payload,
    secret,
    "sha256=invalid-signature",
)
print("Invalid signature rejected: PASS")