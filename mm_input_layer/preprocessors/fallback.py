import json
import os

from ..schema import build_schema


def process_fallback(file_path: str) -> dict:
    """Read a plain-text-like file and wrap it in the standardized schema."""
    ext = os.path.splitext(file_path)[1].lower()
    source_format = ext or "application/octet-stream"

    if not os.path.exists(file_path):
        return build_schema(
            input_type="other",
            content="",
            source_format=source_format,
            metadata={},
            error=f"File not found: {file_path}",
        )

    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            raw = f.read()
    except Exception as exc:
        return build_schema(
            input_type="other",
            content="",
            source_format=source_format,
            metadata={},
            error=f"Could not read file as text: {exc}",
        )

    if ext == ".json":
        try:
            parsed = json.loads(raw)
            raw = json.dumps(parsed, indent=2)
        except json.JSONDecodeError:
            pass  # fall through and use the raw text as-is

    return build_schema(
        input_type="other",
        content=raw.strip(),
        source_format=source_format,
        metadata={"extraction_method": "direct read"},
    )
