# -*- coding: utf-8 -*-
"""Three persistent visual themes for HomeLib (Python 3.8 / PyQt5)."""

from pathlib import Path
from config import ASSETS_DIR, BACKGROUND_PATH

THEMES = {
    "classic": {
        "title": "سرمه‌ای و طلایی",
        "window": "#071D33", "sidebar": "#061C32", "panel": "#103452",
        "panel_alt": "#142F48", "border": "#35536B", "accent": "#D9AD4F",
        "accent_text": "#F2D58E", "text": "#F7F5EF", "muted": "#B8C5D0",
        "input": "#FFFFFF", "input_text": "#14283C", "table": "#F8F6F0",
        "table_alt": "#E9EDF0", "selection": "#D8B35F", "header": "#173B58",
        "background": str(BACKGROUND_PATH),
    },
    "light": {
        "title": "روشن",
        "window": "#F4F0E7", "sidebar": "#E8DFCF", "panel": "#FFFDF8",
        "panel_alt": "#F1EBDD", "border": "#D2C5AE", "accent": "#A77B35",
        "accent_text": "#79551F", "text": "#283746", "muted": "#687786",
        "input": "#FFFFFF", "input_text": "#263746", "table": "#FFFFFF",
        "table_alt": "#F5F1E8", "selection": "#E8D5A9", "header": "#E7DCC7",
        "background": str(ASSETS_DIR / "light_library.svg"),
    },
    "magic": {
        "title": "کتابخانه جادویی",
        "window": "#1B1422", "sidebar": "#211729", "panel": "#35263B",
        "panel_alt": "#2A1E32", "border": "#66506A", "accent": "#D4AE69",
        "accent_text": "#F3D9A2", "text": "#F8EEDC", "muted": "#C7B8C9",
        "input": "#F8F0E2", "input_text": "#34283A", "table": "#F7F0E4",
        "table_alt": "#EDE2D0", "selection": "#D8BD83", "header": "#49354B",
        "background": str(ASSETS_DIR / "magical_library.svg"),
    },
}


def get_theme(theme_id):
    return THEMES.get(theme_id, THEMES["classic"])


def app_stylesheet(theme_id):
    t = get_theme(theme_id)
    return """
    QWidget { font-family: 'Segoe UI', 'Tahoma'; font-size: 10pt; color: %(text)s; }
    QMainWindow, QWidget#central, QStackedWidget { background: %(window)s; }
    QWidget#sidebar { background: %(sidebar)s; border-left: 2px solid %(accent)s; }
    QLabel#sideLogo { color: %(accent_text)s; font-size: 15px; font-weight: bold; padding: 10px; border-bottom: 1px solid %(accent)s; }
    QPushButton#navButton { background: %(panel)s; color: %(text)s; border: 1px solid %(border)s; border-radius: 7px; padding: 7px 10px; font-size: 11px; font-weight: bold; text-align: right; }
    QPushButton#navButton:hover { background: %(panel_alt)s; border: 1px solid %(accent)s; }
    QPushButton#navButton[active="true"] { background: %(accent)s; color: %(sidebar)s; border: 2px solid %(accent_text)s; }
    QLabel#versionLabel, QLabel#mutedLabel { color: %(muted)s; font-size: 10px; }
    QLabel#pageTitle { color: %(accent_text)s; font-size: 20px; font-weight: bold; padding: 7px; }
    QTableWidget { background: %(table)s; alternate-background-color: %(table_alt)s; color: %(input_text)s; gridline-color: %(border)s; selection-background-color: %(selection)s; selection-color: %(input_text)s; border: 1px solid %(border)s; border-radius: 6px; }
    QHeaderView::section { background: %(header)s; color: %(accent_text)s; padding: 7px; border: 1px solid %(border)s; font-weight: bold; }
    QLineEdit, QTextEdit, QComboBox, QSpinBox, QDoubleSpinBox { background: %(input)s; color: %(input_text)s; border: 1px solid %(border)s; border-radius: 5px; padding: 6px; }
    QPushButton { color: %(text)s; background: %(panel)s; border: 1px solid %(border)s; border-radius: 6px; padding: 7px 12px; }
    QPushButton:hover { background: %(panel_alt)s; border-color: %(accent)s; }
    QTabWidget::pane { border: 1px solid %(border)s; }
    QTabBar::tab { background: %(header)s; color: %(text)s; padding: 8px 14px; }
    QTabBar::tab:selected { background: %(accent)s; color: %(sidebar)s; }
    QCheckBox { color: %(text)s; }
    QComboBox QAbstractItemView { background: %(input)s; color: %(input_text)s; selection-background-color: %(selection)s; }
    """ % t


def dashboard_stylesheet(theme_id):
    t = get_theme(theme_id)
    if theme_id == "light":
        panel = "rgba(255, 253, 248, 238)"
        date_panel = "rgba(255, 253, 248, 238)"
    elif theme_id == "magic":
        panel = "rgba(35, 24, 42, 232)"
        date_panel = "rgba(27, 19, 34, 238)"
    else:
        panel = "rgba(5, 29, 51, 225)"
        date_panel = "rgba(5, 29, 51, 220)"
    return """
    QWidget#dashboard { background: transparent; }
    QFrame#datePanel { background-color: %(date)s; border: 2px solid %(accent)s; border-radius: 17px; }
    QLabel#dateText { color: %(text)s; font-size: 13px; font-weight: bold; }
    QLabel#digitalTime { color: %(accent_text)s; font-size: 25px; font-weight: bold; }
    QLabel#welcomeTitle { color: %(accent_text)s; font-size: 27px; font-weight: bold; }
    QLabel#brandLabel { color: %(accent_text)s; font-size: 17px; font-weight: bold; }
    QLabel#welcomeSubtitle { color: %(text)s; font-size: 12px; }
    QFrame#statCard, QFrame#quoteCard { background-color: %(panel)s; border: 2px solid %(accent)s; border-radius: 17px; }
    QLabel#statIcon, QLabel#sectionHeading, QLabel#quoteAuthor, QLabel#footerText { color: %(accent_text)s; }
    QLabel#statIcon { font-size: 25px; font-weight: bold; }
    QLabel#statValue { color: %(text)s; font-size: 27px; font-weight: bold; }
    QLabel#statTitle { color: %(text)s; font-size: 12px; font-weight: bold; }
    QLabel#sectionHeading { font-size: 16px; font-weight: bold; }
    QLabel#quoteText { color: %(text)s; font-size: 19px; font-weight: bold; }
    QLabel#quoteAuthor, QLabel#footerText { font-size: 12px; }
    """ % {"date": date_panel, "panel": panel, "accent": t["accent"],
           "accent_text": t["accent_text"], "text": t["text"]}


def background_for_theme(theme_id):
    return Path(get_theme(theme_id)["background"])
