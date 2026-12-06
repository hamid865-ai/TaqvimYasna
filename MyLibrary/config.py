from pathlib import Path
import os
import sys


def resource_path(relative_path):
    """Return a bundled resource path for source runs and PyInstaller builds."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base_path = Path(sys._MEIPASS)
    else:
        base_path = Path(__file__).resolve().parent
    return base_path / relative_path


APP_NAME = "کتابخانه شخصی من"
ROOT_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
ASSETS_DIR = resource_path("assets")

# A frozen application must not try to write its database beside the EXE
# (Program Files is normally not writable for standard users).
if getattr(sys, "frozen", False):
    LOCAL_APP_DATA = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local")))
    DATA_DIR = LOCAL_APP_DATA / "MyHomeLibrary"
else:
    DATA_DIR = Path(__file__).resolve().parent / "data"

DB_PATH = DATA_DIR / "library.db"
BACKGROUND_PATH = ASSETS_DIR / "dashboard_bg.png"
SCHEMA_PATH = resource_path("database/schema.sql")
INITIAL_DB_PATH = resource_path("data/library.db")

NAVY = "#14283C"
NAVY_LIGHT = "#203B54"
GOLD = "#D6B56D"
WHITE = "#F7F5EF"
TEXT_MUTED = "#D3DCE5"
