import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Uu tien bien moi truong he thong -> .env o thu muc goc -> database/project.env (du phong cuc bo)
ROOT_ENV_FILE = BASE_DIR / ".env"
ENV_FILE = BASE_DIR / "database" / "project.env"
load_dotenv(ROOT_ENV_FILE, override=False)
load_dotenv(ENV_FILE, override=False)

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "hueuni_tutordb"),
    "charset": "utf8mb4",
    "use_unicode": True,
}
