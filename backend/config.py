import os
import tempfile
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # Fallback if python-dotenv is not installed yet
    def load_dotenv(dotenv_path: Path | str | None = None, **_: object) -> bool:
        if not dotenv_path:
            return False
        path = Path(dotenv_path)
        if not path.is_file():
            return False
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            os.environ.setdefault(key.strip(), val.strip())
        return True

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent

# Load .env from project root or backend directory
load_dotenv(PROJECT_ROOT / ".env")
load_dotenv(BASE_DIR / ".env")


def get_gemini_api_key() -> str:
    return os.getenv("GEMINI_API_KEY", "").strip()


def get_gemini_model() -> str:
    return os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash"


def is_vercel() -> bool:
    return bool(os.getenv("VERCEL") or os.getenv("VERCEL_ENV"))


def get_database_path() -> Path:
    raw_path = os.getenv("DATABASE_PATH", "").strip()
    if raw_path:
        path = Path(raw_path)
        return path if path.is_absolute() else BASE_DIR / path
    if is_vercel():
        return Path(tempfile.gettempdir()) / "assistant.db"
    return BASE_DIR / "assistant.db"


def get_frontend_origins() -> list[str]:
    raw = os.getenv("FRONTEND_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
    origins = [origin.strip() for origin in raw.split(",") if origin.strip()]
    vercel_url = os.getenv("VERCEL_URL", "").strip()
    if vercel_url:
        origins.append(f"https://{vercel_url}")
    return origins
