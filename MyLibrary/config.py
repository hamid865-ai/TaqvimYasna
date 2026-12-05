from pathlib import Path

APP_NAME = "کتابخانه شخصی من"
ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
ASSETS_DIR = ROOT_DIR / "assets"
DB_PATH = DATA_DIR / "library.db"
BACKGROUND_PATH = ASSETS_DIR / "dashboard_bg.png"

NAVY = "#14283C"
NAVY_LIGHT = "#203B54"
GOLD = "#D6B56D"
WHITE = "#F7F5EF"
TEXT_MUTED = "#D3DCE5"
