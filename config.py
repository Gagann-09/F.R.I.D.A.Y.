"""Small, local configuration for the Phase 1 generation pipeline."""

OLLAMA_BASE_URL = "http://127.0.0.1:11434"
OLLAMA_CHAT_URL = f"{OLLAMA_BASE_URL}/api/chat"
OLLAMA_TAGS_URL = f"{OLLAMA_BASE_URL}/api/tags"

PRIMARY_MODEL = "qwen3.5:2b-q4_K_M"
FALLBACK_MODELS = ("qwen3.5:4b",)

OLLAMA_CONNECT_READ_TIMEOUT = 60
OLLAMA_MODEL_LIST_TIMEOUT = 3
GENERATION_MAX_SECONDS = 180
MAX_GENERATED_TOKENS = 160
CONTEXT_TOKENS = 4096
PRIMARY_ATTEMPTS = 2

# Logs contain timing, model and error categories only; never prompts or replies.
LOG_LEVEL = "INFO"
LOG_FILE = "friday.log"
LOG_MAX_BYTES = 1_000_000
LOG_BACKUP_COUNT = 3
