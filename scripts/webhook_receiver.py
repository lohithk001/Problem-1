import hashlib
import hmac
import json
import sys
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException, Request
import uvicorn

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.core.config import settings

app = FastAPI(title="Problem 1 - Webhook Receiver")

@app.post("/webhooks/test")
async def receive_webhook(
    request: Request,
    x_webhook_signature: str = Header(...),
    x_webhook_timestamp: str = Header(...),
    x_webhook_event_id: str = Header(...),
):
    raw_body = await request.body()

    expected_signature = "sha256=" + hmac.new(
        settings.WEBHOOK_SECRET.encode("utf-8"),
        raw_body,
        hashlib.sha256,
    ).hexdigest()

    if not hmac.compare_digest(
        expected_signature,
        x_webhook_signature,
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid webhook signature",
        )

    try:
        payload = json.loads(raw_body)
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Invalid JSON payload",
        )

    if payload.get("event_id") != x_webhook_event_id:
        raise HTTPException(
            status_code=400,
            detail="Event ID mismatch",
        )

    if payload.get("timestamp") != x_webhook_timestamp:
        raise HTTPException(
            status_code=400,
            detail="Timestamp mismatch",
        )

    print("\n========== WEBHOOK RECEIVED ==========")
    print(json.dumps(payload, indent=4))
    print("Signature: VALID")
    print("======================================\n")

    return {
        "received": True,
        "signature_valid": True,
        "event_id": x_webhook_event_id,
    }

if __name__ == "__main__":
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=9000,
    )