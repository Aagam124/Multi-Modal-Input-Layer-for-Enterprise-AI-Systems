"""

Standardized schema:
{
    "input_type": "text" | "voice" | "image" | "document" | "other",
    "content": "<normalized text content>",
    "source_format": "<mime type or file extension>",
    "timestamp": "<ISO 8601 UTC timestamp>",
    "metadata": { ... modality-specific + error info ... },
}
"""
from datetime import datetime, timezone
from typing import Any, Dict, Optional

VALID_INPUT_TYPES = {"text", "voice", "image", "document", "other"}


def build_schema(
    input_type: str,
    content: str,
    source_format: str,
    metadata: Optional[Dict[str, Any]] = None,
    error: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Build a standardized schema instance.

    Parameters
    ----------
    input_type: one of "text", "voice", "image", "document", "other"
    content: the normalized text content (empty string if extraction failed)
    source_format: mime type or file extension of the original input
    metadata: modality-specific metadata (model used, duration, etc.)
    error: if processing failed, a short human-readable error description.
           Stored in metadata rather than raised, so a single bad input
           doesn't take down a batch — see Section 7.4 of the report.
    """
    if input_type not in VALID_INPUT_TYPES:
        raise ValueError(
            f"Invalid input_type '{input_type}'. Must be one of {VALID_INPUT_TYPES}."
        )

    meta = dict(metadata or {})
    if error:
        meta["error"] = error
        meta["success"] = False
    else:
        meta.setdefault("success", True)

    return {
        "input_type": input_type,
        "content": content or "",
        "source_format": source_format,
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "metadata": meta,
    }


def is_success(schema_instance: Dict[str, Any]) -> bool:
    """Convenience check used by the router/agent to see if preprocessing succeeded."""
    return bool(schema_instance.get("metadata", {}).get("success", True))
