
import httpx

from app.core.config import settings


class GeminiClient:

    BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"

    @staticmethod
    async def generate_text(
        system_instruction: str,
        user_prompt: str,
    ) -> str:

        if not settings.GEMINI_API_KEY:
            raise RuntimeError(
                "Gemini API key is not configured."
            )

        url = (
            f"{GeminiClient.BASE_URL}/"
            f"{settings.GEMINI_MODEL}:generateContent"
        )

        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": settings.GEMINI_API_KEY,
        }

        payload = {
            "systemInstruction": {
                "parts": [
                    {"text": system_instruction}
                ]
            },
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {"text": user_prompt}
                    ],
                }
            ],
            "generationConfig": {
                "temperature": 0.4,
                "maxOutputTokens": 300,
            },
        }

        async with httpx.AsyncClient(
            timeout=settings.GEMINI_TIMEOUT_SECONDS
        ) as client:

            response = await client.post(
                url,
                headers=headers,
                json=payload,
            )

            response.raise_for_status()

            data = response.json()

        candidates = data.get("candidates", [])

        if not candidates:
            raise RuntimeError(
                "Gemini returned no response candidates."
            )

        parts = (
            candidates[0]
            .get("content", {})
            .get("parts", [])
        )

        generated_text = "\n".join(
            part["text"]
            for part in parts
            if isinstance(part.get("text"), str)
        ).strip()

        if not generated_text:
            raise RuntimeError(
                "Gemini returned an empty response."
            )

        return generated_text
