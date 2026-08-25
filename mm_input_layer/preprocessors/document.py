import base64
import os

from .. import config
from ..hf_client import call_chat_completion, InferenceError
from ..schema import build_schema

OCR_PROMPT = (
    "Transcribe all text visible in this image exactly as it appears, "
    "preserving line breaks. Reply with only the transcribed text."
)


def _extract_native_pdf_text(file_path: str) -> str:
    """Try pdfplumber first, then PyPDF2, as noted in the report's stack."""
    text = ""
    try:
        import pdfplumber

        with pdfplumber.open(file_path) as pdf:
            text = "\n".join(page.extract_text() or "" for page in pdf.pages)
    except Exception:
        text = ""

    if text.strip():
        return text

    try:
        import PyPDF2

        with open(file_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception:
        text = ""

    return text


def _extract_docx_text(file_path: str) -> str:
    try:
        import docx  # python-docx

        document = docx.Document(file_path)
        return "\n".join(p.text for p in document.paragraphs)
    except Exception:
        return ""


def _ocr_scanned_pdf(file_path: str):
    """
    Render each PDF page to an image and run OCR via the Hugging Face
    Inference API. Requires the `pdf2image` package and a local `poppler`
    installation. Returns (text, error) — error is None on success.
    """
    try:
        from pdf2image import convert_from_path
        import io
    except ImportError:
        return "", (
            "OCR fallback requires 'pdf2image' and a local poppler install; "
            "not available in this environment."
        )

    try:
        pages = convert_from_path(file_path)
    except Exception as exc:
        return "", f"Failed to rasterize PDF pages for OCR: {exc}"

    page_texts = []
    for page_image in pages:
        buf = io.BytesIO()
        page_image.save(buf, format="PNG")
        b64_image = base64.b64encode(buf.getvalue()).decode("ascii")
        data_url = f"data:image/png;base64,{b64_image}"
        try:
            response = call_chat_completion(
                config.TROCR_MODEL,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": OCR_PROMPT},
                            {"type": "image_url", "image_url": {"url": data_url}},
                        ],
                    }
                ],
                max_tokens=1024,
            )
            result = response.json()
            choices = result.get("choices") or []
            if choices:
                page_texts.append(choices[0]["message"].get("content", "").strip())
        except InferenceError as exc:
            return "\n".join(page_texts), f"OCR failed partway through: {exc}"

    return "\n".join(page_texts), None


def process_document(file_path: str) -> dict:
    """Extract text from a document, falling back to OCR if needed."""
    ext = os.path.splitext(file_path)[1].lower()
    source_format = ext or "application/octet-stream"

    if not os.path.exists(file_path):
        return build_schema(
            input_type="document",
            content="",
            source_format=source_format,
            metadata={"extraction_method": None},
            error=f"File not found: {file_path}",
        )

    if ext == ".docx":
        text = _extract_docx_text(file_path)
        return build_schema(
            input_type="document",
            content=text,
            source_format=source_format,
            metadata={"extraction_method": "python-docx"},
            error=None if text.strip() else "python-docx returned no text.",
        )

    if ext == ".pdf":
        text = _extract_native_pdf_text(file_path)
        if text.strip():
            return build_schema(
                input_type="document",
                content=text,
                source_format=source_format,
                metadata={"extraction_method": "native (pdfplumber/PyPDF2)"},
            )

        # No native text found — treat as scanned and fall back to OCR.
        ocr_text, ocr_error = _ocr_scanned_pdf(file_path)
        return build_schema(
            input_type="document",
            content=ocr_text,
            source_format=source_format,
            metadata={"extraction_method": "ocr (trocr fallback)", "model_used": config.TROCR_MODEL},
            error=ocr_error,
        )

    return build_schema(
        input_type="document",
        content="",
        source_format=source_format,
        metadata={"extraction_method": None},
        error=f"Unsupported document extension '{ext}'. Use the fallback extractor instead.",
    )
