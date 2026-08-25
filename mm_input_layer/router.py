import os
from typing import Optional

from . import config
from .preprocessors import (
    process_text,
   
    process_image,
    process_document,
    process_fallback,
)
from .schema import build_schema


def _detect_modality(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()
    if ext in config.IMAGE_EXTENSIONS:
        return "image"
    
    if ext in config.DOCUMENT_EXTENSIONS:
        return "document"
    return "other"


def route(
    file_path: Optional[str] = None,
    text: Optional[str] = None,
    input_type: Optional[str] = None,
) -> dict:
    """
    Route a single input through the Multi-Modal Input Layer and return
    a standardized schema instance.

    Exactly one of `text` or `file_path` should be provided. `input_type`
    can be used to force a specific modality (e.g. "voice") instead of
    relying on file-extension detection.

    Any unexpected exception from a preprocessor is caught here so a
    single bad input never crashes the caller — it is reported via the
    schema's metadata.error field instead (Section 7.4).
    """
    if text is not None and file_path is not None:
        raise ValueError("Provide either `text` or `file_path`, not both.")

    try:
        if text is not None:
            return process_text(text)

        if file_path is None:
            raise ValueError("Either `text` or `file_path` must be provided.")

        modality = input_type or _detect_modality(file_path)

        if modality == "voice":
            return process_voice(file_path)
        if modality == "image":
            return process_image(file_path)
        if modality == "document":
            return process_document(file_path)
        return process_fallback(file_path)

    except Exception as exc:  # last-resort safety net for the whole pipeline
        return build_schema(
            input_type=input_type or "other",
            content="",
            source_format=os.path.splitext(file_path)[1] if file_path else "unknown",
            metadata={},
            error=f"Unhandled router error: {exc}",
        )
