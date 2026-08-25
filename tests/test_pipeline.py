"""
Offline unit tests — cover the schema mapper, text preprocessor, fallback
extractor, and router dispatch logic. None of these require network
access or an HF_API_TOKEN, so they can run in CI.

Run with:  python -m pytest tests/ -v
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mm_input_layer.schema import build_schema, is_success
from mm_input_layer.preprocessors.text import process_text
from mm_input_layer.preprocessors.fallback import process_fallback
from mm_input_layer.router import route


def test_build_schema_shape():
    result = build_schema("text", "hello", "text/plain", metadata={"foo": "bar"})
    assert set(result.keys()) == {"input_type", "content", "source_format", "timestamp", "metadata"}
    assert result["input_type"] == "text"
    assert result["content"] == "hello"
    assert result["metadata"]["foo"] == "bar"
    assert is_success(result) is True


def test_build_schema_invalid_type_raises():
    try:
        build_schema("video", "x", "text/plain")
        assert False, "expected ValueError"
    except ValueError:
        pass


def test_build_schema_error_sets_success_false():
    result = build_schema("voice", "", "audio/wav", error="model timed out")
    assert is_success(result) is False
    assert result["metadata"]["error"] == "model timed out"


def test_process_text_basic():
    result = process_text("  Hello world  ")
    assert result["content"] == "Hello world"
    assert result["input_type"] == "text"
    assert "token_count" in result["metadata"]
    assert is_success(result)


def test_process_fallback_reads_text_file(tmp_path=None):
    tmp_dir = tempfile.mkdtemp()
    file_path = os.path.join(tmp_dir, "note.txt")
    with open(file_path, "w") as f:
        f.write("some plain text content")

    result = process_fallback(file_path)
    assert result["content"] == "some plain text content"
    assert result["input_type"] == "other"
    assert is_success(result)


def test_process_fallback_pretty_prints_json(tmp_path=None):
    tmp_dir = tempfile.mkdtemp()
    file_path = os.path.join(tmp_dir, "data.json")
    with open(file_path, "w") as f:
        json.dump({"a": 1}, f)

    result = process_fallback(file_path)
    assert json.loads(result["content"]) == {"a": 1}


def test_process_fallback_missing_file_reports_error():
    result = process_fallback("/nonexistent/path.txt")
    assert is_success(result) is False
    assert "not found" in result["metadata"]["error"].lower()


def test_router_dispatches_text():
    result = route(text="hi there")
    assert result["input_type"] == "text"
    assert result["content"] == "hi there"


def test_router_detects_modality_by_extension():
    tmp_dir = tempfile.mkdtemp()
    file_path = os.path.join(tmp_dir, "notes.csv")
    with open(file_path, "w") as f:
        f.write("a,b,c")

    result = route(file_path=file_path)
    assert result["input_type"] == "other"  # csv falls through to fallback extractor
    assert result["content"] == "a,b,c"


def test_router_rejects_both_text_and_file():
    try:
        route(text="hi", file_path="somefile.txt")
        assert False, "expected ValueError"
    except ValueError:
        pass


if __name__ == "__main__":
    # Allow running without pytest installed: `python tests/test_pipeline.py`
    import inspect

    tests = [obj for name, obj in list(globals().items()) if name.startswith("test_")]
    passed, failed = 0, 0
    for test_fn in tests:
        try:
            test_fn()
            print(f"PASS: {test_fn.__name__}")
            passed += 1
        except AssertionError as e:
            print(f"FAIL: {test_fn.__name__} — {e}")
            failed += 1
    print(f"\n{passed} passed, {failed} failed")
    sys.exit(1 if failed else 0)
