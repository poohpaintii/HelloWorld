import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

BASE_DIR = Path(__file__).parent
STORAGE_DIR = BASE_DIR / "storage"
LOCAL_WARDROBE = STORAGE_DIR / "wardrobe"
DB_PATH = STORAGE_DIR / "dressroom.db"

GOOGLE_CLIENT_SECRET_FILE = os.getenv("GOOGLE_CLIENT_SECRET_FILE", "")
GOOGLE_TOKEN_FILE = os.getenv("GOOGLE_TOKEN_FILE", str(STORAGE_DIR / "token.json"))
DRIVE_ROOT_FOLDER_ID = os.getenv("DRIVE_ROOT_FOLDER_ID", "")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-image")
TRYON_PROVIDER = os.getenv("TRYON_PROVIDER") or ("gemini" if GEMINI_API_KEY else "mock")  # mock | gemini | replicate
REPLICATE_API_TOKEN = os.getenv("REPLICATE_API_TOKEN", "")
REPLICATE_MODEL_VERSION = os.getenv("REPLICATE_MODEL_VERSION", "")
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")

CATEGORIES = {
    "tops": "01_TOPS", "pants": "02_PANTS", "skirts": "03_SKIRTS",
    "shoes": "04_SHOES", "bags": "05_BAGS", "accessories": "06_ACCESSORIES", "dresses": "09_DRESSES",
}
MODEL_FOLDER = "07_MY_MODEL"
FINISH_FOLDER = "08_FINISH_LOOK"
