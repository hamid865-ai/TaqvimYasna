import sys
import shutil
from pathlib import Path
from PyQt5.QtWidgets import QApplication, QMessageBox
from PyQt5.QtGui import QIcon
from PyQt5.QtCore import QTimer
from config import APP_NAME, DATA_DIR, DB_PATH, SCHEMA_PATH, INITIAL_DB_PATH, ICON_PATH, LEGACY_DATA_DIR
from database.database import Database
from auth import AuthService
from ui.auth_dialog import FirstAdminDialog, LoginDialog
from ui.main_window import MainWindow

STYLESHEET = """
QWidget { font-family: 'Segoe UI', 'Tahoma'; font-size: 10pt; }
QMainWindow, #central { background: #101F30; }
#sidebar { background: #102236; border-right: 1px solid #34495D; }
#sideLogo { color: #E0C27B; font-size: 17pt; font-weight: bold; padding: 14px; }
#navButton { color: #E8EDF2; text-align: right; padding: 12px 14px; border: 0; border-radius: 7px; background: transparent; }
#navButton:hover { background: #29445D; }
#navButton:disabled { color: #7D8995; }
#navButton[active="true"] { color: #F1D38A; background: #29445D; border-right: 3px solid #D6B56D; }
#versionLabel { color: #8192A2; font-size: 8pt; }
#dashboard { border-image: none; background-color: #152B40; }
#welcomeTitle { color: #FFFFFF; font-size: 23pt; font-weight: bold; }
#welcomeSubtitle { color: #C8D3DD; font-size: 10pt; }
#brandLabel { color: #E0C27B; font-size: 15pt; font-weight: bold; letter-spacing: 2px; }
#statCard, #quoteCard, #musicPlayer { background: rgba(28, 52, 74, 235); border: 1px solid #3A5268; border-radius: 12px; }
#statValue { color: #F0D58F; font-size: 23pt; font-weight: bold; }
#statTitle { color: #D5DEE6; font-size: 9pt; }
#sectionHeading { color: #E4C77D; font-size: 12pt; font-weight: bold; }
#quoteText { color: #FFF4D8; font-size: 18pt; font-weight: bold; padding: 12px 30px; }
#quoteAuthor { color: #D8C18C; font-size: 9pt; }
#trackLabel { color: #FFFFFF; font-weight: bold; }
QPushButton { color: #F6F2E9; background: #304B64; border: 1px solid #50677B; border-radius: 6px; padding: 7px 12px; }
QPushButton:hover { background: #42617C; }
QSlider::groove:horizontal { height: 5px; background: #617386; border-radius: 2px; }
QSlider::handle:horizontal { background: #D6B56D; width: 13px; margin: -5px 0; border-radius: 6px; }
QListWidget { color: #F7F5EF; background: #172D42; border: 1px solid #43596D; border-radius: 6px; }
#footerText { color: #D6B56D; font-size: 9pt; }
"""


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not DB_PATH.exists():
        previous_install_db = LEGACY_DATA_DIR / "library.db"
        if previous_install_db.is_file():
            shutil.copy2(str(previous_install_db), str(DB_PATH))
        else:
            legacy_db = Path(sys.executable).resolve().parent / "data" / "library.db"
            if getattr(sys, "frozen", False) and legacy_db.is_file():
                shutil.copy2(str(legacy_db), str(DB_PATH))
            elif INITIAL_DB_PATH.is_file():
                shutil.copy2(str(INITIAL_DB_PATH), str(DB_PATH))
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    if ICON_PATH.is_file():
        app.setWindowIcon(QIcon(str(ICON_PATH)))
    app.setLayoutDirection(2)
    app.setStyleSheet(STYLESHEET)
    database = Database(DB_PATH, SCHEMA_PATH)
    auth = AuthService(database)

    state = {"window": None}

    def open_login():
        if auth.user_count() == 0:
            setup = FirstAdminDialog()
            if setup.exec_() != setup.Accepted:
                app.quit()
                return
            try:
                first_user = auth.create_user(
                    setup.username.text(), setup.display_name.text(),
                    setup.password.text(), "admin"
                )
                auth.claim_legacy_records(first_user["UserID"])
            except Exception as exc:
                QMessageBox.critical(None, "راه‌اندازی ناموفق", str(exc))
                app.quit()
                return

        login = LoginDialog(auth)
        if login.exec_() != login.Accepted:
            app.quit()
            return
        window = MainWindow(database, DB_PATH, login.user, auth)
        state["window"] = window
        window.logoutRequested.connect(lambda: switch_user(window))
        window.exitRequested.connect(app.quit)
        window.show()

    def switch_user(old_window):
        old_window.allow_logout_close = True
        old_window.close()
        state["window"] = None
        QTimer.singleShot(0, open_login)

    app.setQuitOnLastWindowClosed(False)
    open_login()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
