"""
Central configuration for the Multi-Modal Input Layer.

All settings can be overridden via environment variables (see .env.example).
"""
import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # python-dotenv is optional; env vars can also be set directly
    pass

# Hugging Face Inference API token. Get one at https://huggingface.co/settings/tokens
HF_API_TOKEN = os.getenv("HF_API_TOKEN", "")


HF_INFERENCE_BASE_URL = "https://router.huggingface.co/hf-inference/models"
HF_CHAT_BASE_URL = "https://router.huggingface.co/v1"


WHISPER_MODEL = os.getenv("WHISPER_MODEL", "openai/whisper-base")


VLM_MODEL = os.getenv("VLM_MODEL", "zai-org/GLM-4.5V:novita")
# Kept for backwards-compat / display purposes only; no longer called directly.
BLIP_MODEL = os.getenv("BLIP_MODEL", VLM_MODEL)
TROCR_MODEL = os.getenv("TROCR_MODEL", VLM_MODEL)

# Request behaviour
REQUEST_TIMEOUT_SECONDS = float(os.getenv("REQUEST_TIMEOUT_SECONDS", "30"))
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "2"))
RETRY_BACKOFF_SECONDS = float(os.getenv("RETRY_BACKOFF_SECONDS", "2"))

# File type routing
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp"}
AUDIO_EXTENSIONS = {".wav", ".mp3", ".m4a", ".flac", ".ogg"}
DOCUMENT_EXTENSIONS = {".pdf", ".docx"}
FALLBACK_TEXT_EXTENSIONS = {".txt", ".csv", ".md", ".json"}
