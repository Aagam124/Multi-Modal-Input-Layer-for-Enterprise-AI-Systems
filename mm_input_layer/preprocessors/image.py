import base64
import mimetypes
import os

from .. import config
from ..hf_client import call_chat_completion, InferenceError
from ..schema import build_schema

CAPTION_PROMPT = "Describe this image in one concise sentence."


def process_image(file_path: str) -> dict:
    """Caption an image file and wrap the result in the standardized schema."""
    mime_type = mimetypes.guess_type(file_path)[0] or "application/octet-stream"
    source_format = mime_type

    try:
        with open(file_path, "rb") as f:
            image_bytes = f.read()
    except FileNotFoundError as exc:
        return build_schema(
            input_type="image",
            content="",
            source_format=source_format,
            metadata={"model_used": config.VLM_MODEL},
            error=f"File not found: {exc}",
        )

    b64_image = base64.b64encode(image_bytes).decode("ascii")
    data_url = f"data:{mime_type};base64,{b64_image}"

    try:
        response = call_chat_completion(
            config.VLM_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": CAPTION_PROMPT},
                        {"type": "image_url", "image_url": {"url": data_url}},
                    ],
                }
            ],
            max_tokens=600,
        )
        print("\n========== MODEL RESPONSE ==========")
        print(response.text)
        print("====================================\n")
        result = response.json()
        choices = result.get("choices") or []
        caption = choices[0]["message"].get("content", "").strip() if choices else ""
        return build_schema(
            input_type="image",
            content=caption,
            source_format=source_format,
            metadata={"model_used": config.VLM_MODEL},
        )
    except InferenceError as exc:
        return build_schema(
            input_type="image",
            content="",
            source_format=source_format,
            metadata={"model_used": config.VLM_MODEL},
            error=str(exc),
        )
