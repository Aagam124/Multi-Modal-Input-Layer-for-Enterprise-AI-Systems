import time
import requests

from . import config


class InferenceError(Exception):
    """Raised when a Hugging Face API call fails after retries."""


def _headers() -> dict:
    if not config.HF_API_TOKEN:
        raise InferenceError(
            "HF_API_TOKEN is not set. Add it to your .env file or export it."
        )

    return {
        "Authorization": f"Bearer {config.HF_API_TOKEN}",
        "Content-Type": "application/json",
    }


def call_inference_api(
    model_id: str,
    data: bytes = None,
    json_payload: dict = None,
) -> requests.Response:

    url = f"{config.HF_INFERENCE_BASE_URL}/{model_id}"

    attempt = 0
    last_error = None

    while attempt <= config.MAX_RETRIES:
        try:
            response = requests.post(
                url,
                headers=_headers(),
                data=data,
                json=json_payload,
                timeout=config.REQUEST_TIMEOUT_SECONDS,
            )

        except requests.exceptions.RequestException as exc:
            last_error = str(exc)
            attempt += 1

            if attempt <= config.MAX_RETRIES:
                time.sleep(
                    config.RETRY_BACKOFF_SECONDS * attempt
                )

            continue

        if response.status_code == 200:
            return response

        if response.status_code in (429, 503):
            last_error = (
                f"HTTP {response.status_code}: "
                f"{response.text[:500]}"
            )

            attempt += 1

            if attempt <= config.MAX_RETRIES:
                time.sleep(
                    config.RETRY_BACKOFF_SECONDS * attempt
                )

            continue

        raise InferenceError(
            f"Inference API call to '{model_id}' failed with "
            f"HTTP {response.status_code}: "
            f"{response.text[:500]}"
        )

    raise InferenceError(
        f"Inference API call to '{model_id}' failed after "
        f"{config.MAX_RETRIES + 1} attempts. "
        f"Last error: {last_error}"
    )


def call_chat_completion(
    model_id: str,
    messages: list,
    max_tokens: int = 1024,
) -> requests.Response:

    url = f"{config.HF_CHAT_BASE_URL}/chat/completions"

    payload = {
        "model": model_id,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": 0.2,
    }

    if "Qwen3" in model_id or "GLM-4.5V" in model_id:
        payload["extra_body"] = {
            "chat_template_kwargs": {
                "enable_thinking": False
            }
        }

    attempt = 0
    last_error = None

    while attempt <= config.MAX_RETRIES:
        try:
            response = requests.post(
                url,
                headers=_headers(),
                json=payload,
                timeout=config.REQUEST_TIMEOUT_SECONDS,
            )

        except requests.exceptions.RequestException as exc:
            last_error = str(exc)
            attempt += 1

            if attempt <= config.MAX_RETRIES:
                time.sleep(
                    config.RETRY_BACKOFF_SECONDS * attempt
                )

            continue

        if response.status_code == 200:
            return response

        if response.status_code in (429, 503):
            last_error = (
                f"HTTP {response.status_code}: "
                f"{response.text[:500]}"
            )

            attempt += 1

            if attempt <= config.MAX_RETRIES:
                time.sleep(
                    config.RETRY_BACKOFF_SECONDS * attempt
                )

            continue

        raise InferenceError(
            f"Chat completion call to '{model_id}' failed with "
            f"HTTP {response.status_code}: "
            f"{response.text[:500]}"
        )

    raise InferenceError(
        f"Chat completion call to '{model_id}' failed after "
        f"{config.MAX_RETRIES + 1} attempts. "
        f"Last error: {last_error}"
    )