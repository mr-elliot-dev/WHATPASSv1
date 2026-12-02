from pathlib import Path
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
REPORT_DIR = ROOT / "reports"
DB_PATH = DATA_DIR / "whatpass.sqlite3"

class Settings(BaseModel):
    app_name: str = "WHATPASS"
    version: str = "1.0"
    programmer: str = "Elliot"
    max_candidates: int = Field(default=5000, ge=1, le=50000)

settings = Settings()
DATA_DIR.mkdir(exist_ok=True)
REPORT_DIR.mkdir(exist_ok=True)
