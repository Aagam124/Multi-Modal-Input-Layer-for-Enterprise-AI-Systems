from ..schema import build_schema

_tokenizer = None
_tokenizer_load_attempted = False


def _get_tokenizer():
    global _tokenizer, _tokenizer_load_attempted
    if _tokenizer_load_attempted:
        return _tokenizer
    _tokenizer_load_attempted = True
    try:
        from transformers import AutoTokenizer  # heavy optional dependency

        _tokenizer = AutoTokenizer.from_pretrained("gpt2")
    except Exception:
        _tokenizer = None
    return _tokenizer


def process_text(text: str) -> dict:
    """Normalize a plain text input into the standardized schema."""
    cleaned = text.strip()

    tokenizer = _get_tokenizer()
    if tokenizer is not None:
        token_count = len(tokenizer.encode(cleaned))
        tokenizer_used = "gpt2 (transformers)"
    else:
        token_count = len(cleaned.split())
        tokenizer_used = "whitespace-split (transformers not installed)"

    return build_schema(
        input_type="text",
        content=cleaned,
        source_format="text/plain",
        metadata={"token_count": token_count, "tokenizer": tokenizer_used},
    )
