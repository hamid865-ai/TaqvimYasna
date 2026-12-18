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
        "title": "روشن طلایی و سورمه‌ای",
        "window": "#F4F1E8", "sidebar": "#14283C", "panel": "#FFFDF7",
        "panel_alt": "#E9E3D5", "border": "#C7B995", "accent": "#C9A34E",
        "accent_text": "#E8CB83", "text": "#263747", "muted": "#667584",
        "input": "#FFFFFF", "input_text": "#263747", "table": "#FFFFFF",
        "table_alt": "#F3F0E7", "selection": "#E8D39A", "header": "#183650",
        "header_text": "#F1D58B", "surface": "rgba(255, 253, 247, 238)",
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
        "background": str(ASSETS_DIR / "magic_hall_3d.svg"),
    },
}


def get_theme(theme_id):
    return THEMES.get(theme_id, THEMES["classic"])


def app_stylesheet(theme_id):
    t = get_theme(theme_id)
    background = t["background"].replace("\\", "/")
    stylesheet = """
    QWidget { font-family: 'Segoe UI', 'Tahoma'; font-size: 10pt; color: %(text)s; }
    QMainWindow, QWidget#central { background: %(window)s; }
    QDialog { background-color: %(window)s; color: %(text)s; }
    QDialog QLabel { color: %(text)s; }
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
    QPushButton#navButton[active="true"], QPushButton#navButton:checked {
        background: %(accent)s; color: %(sidebar)s; border: 2px solid %(accent_text)s;
    }
    QLabel#navGroupText { color: %(accent_text)s; }
    QWidget#navContent { background: transparent; }
    QWidget#navGroupHeader {
        background: %(panel_alt)s; color: %(accent_text)s;
        border: 1px solid %(accent)s; border-radius: 8px;
        padding: 7px 10px; font-size: 11px; font-weight: bold;
        text-align: right;
    }
    QWidget#navGroupHeader:hover, QWidget#navGroupHeader[checked="true"] {
        background: %(panel)s; border: 2px solid %(accent)s;
    }
    QFrame#navGroupPanel {
        background: %(surface)s; border: 1px solid %(border)s;
        border-radius: 8px;
    }
    QScrollArea#navScroll { background: transparent; border: none; }
    QFrame#accountPanel {
        background: %(panel_alt)s; border: 1px solid %(accent)s; border-radius: 10px;
    }
    QLabel#accountName { color: %(accent_text)s; font-size: 12px; font-weight: bold; padding: 4px; }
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
    QLineEdit, QTextEdit, QPlainTextEdit, QTextBrowser, QComboBox,
    QSpinBox, QDoubleSpinBox, QDateEdit, QDateTimeEdit, QTimeEdit,
    QListWidget, QTreeWidget, QTableView {
        background: %(input)s; color: %(input_text)s;
        border: 1px solid %(border)s; border-radius: 6px;
        padding: 5px; selection-background-color: %(selection)s;
        selection-color: %(input_text)s;
    }
    QTextBrowser { background: %(input)s; color: %(input_text)s; }
    QComboBox QAbstractItemView {
        background: %(input)s; color: %(input_text)s;
        selection-background-color: %(selection)s;
        selection-color: %(input_text)s;
    }
    QHeaderView::section { color: %(header_text)s; }
    QTableWidget::item { color: %(input_text)s; }
    QTableWidget QTableCornerButton::section {
        background: %(header)s; border: 1px solid %(border)s;
    }
    QLineEdit:disabled, QTextEdit:disabled, QComboBox:disabled,
    QSpinBox:disabled, QDoubleSpinBox:disabled {
        color: %(muted)s; background: %(panel_alt)s;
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
    QScrollBar:vertical { width: 0px; background: transparent; }
    QScrollBar:horizontal { height: 0px; background: transparent; }
    QToolTip { color: %(text)s; background: %(panel)s; border: 1px solid %(accent)s; }
    """ % dict(t, background=background)
    if theme_id == "magic":
        stylesheet += """
        QGroupBox {
            background: qlineargradient(x1:0, y1:0, x2:0.9, y2:1,
                stop:0 #46304e, stop:0.55 #302239, stop:1 #1c1729);
            border: 1px solid #9a7958; border-top: 2px solid #e4c27e;
            border-radius: 12px; padding: 16px 10px 10px 10px;
        }
        QGroupBox::title {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #73533f, stop:1 #38273b);
            color: #ffe4a3; border: 1px solid #d4ae69;
            border-radius: 6px; padding: 3px 11px;
        }
        QFrame#contentCard, QFrame#statCard, QFrame#quoteCard, QFrame#datePanel {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 rgba(87, 61, 81, 242), stop:0.5 rgba(48, 34, 57, 242),
                stop:1 rgba(25, 23, 42, 245));
            border: 1px solid #a17b55; border-top: 2px solid #e6c47f;
            border-radius: 14px;
        }
        QPushButton {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #644653, stop:0.48 #3e2d43, stop:1 #241e32);
            border: 1px solid #9a7958; border-bottom: 2px solid #d4ae69;
            border-radius: 9px; padding: 8px 13px;
        }
        QPushButton:hover {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #86604f, stop:1 #44304c);
            border: 1px solid #ffe4a3;
        }
        QPushButton:pressed { background: #d4ae69; color: #211729; }
        QTabWidget::pane { border: 1px solid #a17b55; border-radius: 9px; }
        QTabBar::tab { border: 1px solid #806783; margin: 2px; }
        QTabBar::tab:selected { background: #d4ae69; color: #211729; }
        """
    return stylesheet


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
    stylesheet = """
    QWidget#dashboard { background: transparent; }
    QFrame#datePanel { background-color: %(date)s; border: 2px solid %(accent)s; border-radius: 17px; }
    QLabel#dateText { color: %(text)s; font-size: 13px; font-weight: bold; }
    QLabel#digitalTime { color: %(accent_text)s; font-size: 25px; font-weight: bold; }
    QLabel#welcomeGreeting { color: %(text)s; font-size: 15px; font-weight: bold; padding: 5px; }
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
    if theme_id == "magic":
        stylesheet += """
        QWidget#magicMenuWheel { background: transparent; }
        QPushButton#magicWheelButton {
            color: #ffe4a3;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #765347, stop:0.52 #493448, stop:1 #241c30);
            border: 2px solid #d4ae69;
            border-radius: 12px;
            padding: 5px;
            font-size: 11px;
            font-weight: bold;
        }
        QPushButton#magicWheelButton:hover {
            color: #211729;
            background: #f0cf88;
            border: 2px solid #fff0bd;
        }
        QFrame#datePanel, QFrame#statCard, QFrame#quoteCard {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 rgba(91, 62, 82, 238), stop:0.55 rgba(48, 34, 57, 240),
                stop:1 rgba(22, 21, 39, 245));
            border: 1px solid #a17b55; border-top: 2px solid #e6c47f;
            border-radius: 16px;
        }
        QLabel#welcomeGreeting, QLabel#welcomeTitle, QLabel#brandLabel, QLabel#sectionHeading {
            color: #ffe4a3;
        }
        QLabel#statIcon { font-size: 17px; }
        QLabel#statValue { font-size: 19px; }
        QLabel#statTitle { font-size: 10px; }
        QLabel#quoteText { font-size: 14px; }
        QLabel#digitalTime { font-size: 19px; }
        QLabel#dateText { font-size: 11px; }
        """
    return stylesheet


def background_for_theme(theme_id):
    return Path(get_theme(theme_id)["background"])
