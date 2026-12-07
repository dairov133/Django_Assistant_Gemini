
import os
import requests


class GenerationError(Exception):
    pass


def generate_text(prompt, api_key):
    if not api_key:
        raise GenerationError(
            "API кілті енгізілмеген. Render Environment бөлімін тексеріңіз."
        )

    try:
        response = request_text(prompt, api_key)
    except requests.RequestException as error:
    raise GenerationError(
        f"Қосылу қатесі: {type(error).__name__}: {error}"
    ) from error

    if not response.ok:
        raise GenerationError(
            f"Gemini қатесі: HTTP {response.status_code} — {response.text[:1000]}"
        )

    try:
        answer = read_answer(response.json())
    except (ValueError, KeyError, IndexError, TypeError) as error:
        raise GenerationError("API жауабынан мәтін алынбады.") from error

    if not answer.strip():
        raise GenerationError("Модель бос жауап қайтарды.")

    return answer.strip()


MODEL = os.environ.get("GEMINI_MODEL") or "gemini-3.1-flash-lite"


def request_text(prompt, api_key):
    return requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
        headers={"x-goog-api-key": api_key},
        json={
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"maxOutputTokens": 1024},
        },
        timeout=25,
    )


def read_answer(data):
    parts = data["candidates"][0]["content"]["parts"]
    return "\n".join(
        part["text"] for part in parts
        if "text" in part and not part.get("thought")
    )
