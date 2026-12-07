# -*- coding: utf-8 -*-
"""Accessible visual themes and shared styling for HomeLib."""

from pathlib import Path
from config import ASSETS_DIR, BACKGROUND_PATH

THEMES = {
    "classic": {
        "title": "سرمه‌ای و طلایی",
        "window": "#071D33", "sidebar": "#061C32", "panel": "#103452",
        "panel_alt": "#142F48", "border": "#45627A", "accent": "#D9AD4F",
        "accent_text": "#F2D58E", "text": "#F7F5EF", "muted": "#B8C5D0",
        "input": "#FFFFFF", "input_text": "#14283C", "table": "#F8F6F0",
        "table_alt": "#E9EDF0", "selection": "#D8B35F", "header": "#173B58",
        "header_text": "#F2D58E", "surface": "rgba(7, 29, 51, 238)",
        "background": str(BACKGROUND_PATH),
    },
    "light": {
        "title": "روشن",
        "window": "#F4F0E7", "sidebar": "#E8DFCF", "panel": "#FFFDF8",
        "panel_alt": "#F1EBDD", "border": "#D2C5AE", "accent": "#A77B35",
        "accent_text": "#79551F", "text": "#283746", "muted": "#687786",
        "input": "#FFFFFF", "input_text": "#263746", "table": "#FFFFFF",
        "table_alt": "#F5F1E8", "selection": "#E8D5A9", "header": "#E7DCC7",
        "header_text": "#59401F", "surface": "rgba(255, 253, 248, 238)",
        "background": str(ASSETS_DIR / "light_library.svg"),
    },
    "magic": {
        "title": "کتابخانه جادویی",
        "window": "#1B1422", "sidebar": "#211729", "panel": "#35263B",
        "panel_alt": "#2A1E32", "border": "#806783", "accent": "#D4AE69",
        "accent_text": "#F3D9A2", "text": "#F8EEDC", "muted": "#C7B8C9",
        "input": "#F8F0E2", "input_text": "#34283A", "table": "#F7F0E4",
        "table_alt": "#EDE2D0", "selection": "#D8BD83", "header": "#49354B",
        "header_text": "#F3D9A2", "surface": "rgba(27, 20, 34, 238)",
        "background": str(ASSETS_DIR / "magical_library.svg"),
    },
}


def get_theme(theme_id):
    return THEMES.get(theme_id, THEMES["classic"])


def app_stylesheet(theme_id):
    t = get_theme(theme_id)
    background = t["background"].replace("\\", "/")
    return """
    QWidget { font-family: 'Segoe UI', 'Tahoma'; font-size: 10pt; color: %(text)s; }
    QMainWindow, QWidget#central { background: %(window)s; }
    QStackedWidget {
        border-image: url("%(background)s") 0 0 0 0 stretch stretch;
        background-color: %(window)s;
    }
    QStackedWidget > QWidget { background: transparent; }
    QWidget#sidebar { background: %(sidebar)s; border-left: 2px solid %(accent)s; }
    QLabel#sideLogo {
        color: %(accent_text)s; font-size: 15px; font-weight: bold;
        padding: 10px; border-bottom: 1px solid %(accent)s;
    }
    QPushButton#navButton {
        background: %(panel)s; color: %(text)s; border: 1px solid %(border)s;
        border-radius: 8px; padding: 8px 10px; font-size: 11px;
        font-weight: bold; text-align: right;
    }
    QPushButton#navButton:hover { background: %(panel_alt)s; border: 1px solid %(accent)s; }
    QPushButton#navButton[active="true"] {
        background: %(accent)s; color: %(sidebar)s; border: 2px solid %(accent_text)s;
    }
    QLabel#versionLabel, QLabel#mutedLabel { color: %(muted)s; font-size: 10px; }
    QLabel#pageTitle {
        color: %(accent_text)s; background: %(surface)s; border: 1px solid %(border)s;
        border-right: 4px solid %(accent)s; border-radius: 8px;
        font-size: 20px; font-weight: bold; padding: 9px 12px;
    }
    QLabel { background: transparent; }
    QGroupBox {
        color: %(accent_text)s; background-color: %(surface)s;
        border: 1px solid %(border)s; border-radius: 10px;
        margin-top: 16px; padding: 14px 10px 10px 10px; font-weight: bold;
    }
    QGroupBox::title {
        subcontrol-origin: margin; subcontrol-position: top right;
        right: 12px; padding: 2px 9px; background-color: %(panel)s;
        color: %(accent_text)s; border: 1px solid %(accent)s; border-radius: 5px;
    }
    QFrame#contentCard {
        background-color: %(surface)s; border: 1px solid %(border)s;
        border-radius: 12px;
    }
    QTableWidget {
        background: %(table)s; alternate-background-color: %(table_alt)s;
        color: %(input_text)s; gridline-color: %(border)s;
        selection-background-color: %(selection)s; selection-color: %(input_text)s;
        border: 1px solid %(border)s; border-radius: 7px;
    }
    QHeaderView::section {
        background: %(header)s; color: %(header_text)s; padding: 8px;
        border: 1px solid %(border)s; font-weight: bold;
    }
    QLineEdit, QTextEdit, QPlainTextEdit, QComboBox, QSpinBox, QDoubleSpinBox {
        background: %(input)s; color: %(input_text)s; border: 1px solid %(border)s;
        border-radius: 6px; padding: 7px; selection-background-color: %(selection)s;
    }
    QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QSpinBox:focus {
        border: 2px solid %(accent)s; padding: 6px;
    }
    QPushButton {
        color: %(text)s; background: %(panel)s; border: 1px solid %(border)s;
        border-radius: 7px; padding: 8px 13px; font-weight: bold;
    }
    QPushButton:hover { background: %(panel_alt)s; border-color: %(accent)s; }
    QPushButton:pressed { background: %(accent)s; color: %(sidebar)s; }
    QTabWidget::pane { border: 1px solid %(border)s; border-radius: 7px; }
    QTabBar::tab {
        background: %(header)s; color: %(header_text)s;
        padding: 9px 15px; border-top-left-radius: 6px; border-top-right-radius: 6px;
    }
    QTabBar::tab:selected { background: %(accent)s; color: %(sidebar)s; }
    QCheckBox, QRadioButton { color: %(text)s; spacing: 7px; }
    QComboBox QAbstractItemView {
        background: %(input)s; color: %(input_text)s;
        selection-background-color: %(selection)s;
    }
    QScrollArea { background: transparent; border: none; }
    QToolTip { color: %(text)s; background: %(panel)s; border: 1px solid %(accent)s; }
    """ % dict(t, background=background)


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
