# -*- coding: utf-8 -*-
from PyQt5.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QStackedWidget, QMessageBox, QDialog
from PyQt5.QtCore import Qt, pyqtSignal
from ui.dashboard import Dashboard
from ui.pages import build_pages
from ui.auth_dialog import UsersDialog


class MainWindow(QMainWindow):
    logoutRequested = pyqtSignal()
    exitRequested = pyqtSignal()

    def __init__(self, database, db_path, current_user, auth):
        super().__init__()
        self.database = database
        self.current_user = current_user
        self.auth = auth
        self.nav_buttons = []
        self.setWindowTitle("خانه کتاب | HomeLib")
        self.resize(1320, 860)
        self.setMinimumSize(1000, 680)

        central = QWidget()
        central.setObjectName("central")
        self.setCentralWidget(central)
        outer = QHBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        outer.setDirection(QHBoxLayout.RightToLeft)

        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(230)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(12, 18, 12, 14)
        side.setSpacing(6)

        logo = QLabel("⌂\nHOMELIB\nخانه کتاب")
        logo.setObjectName("sideLogo")
        logo.setAlignment(Qt.AlignCenter)
        side.addWidget(logo)
        side.addSpacing(8)

        self.stack = QStackedWidget()
        self.dashboard = Dashboard(database)
        self.stack.addWidget(self.dashboard)
        self.pages = [("داشبورد", self.dashboard)]
        for title, page in build_pages(database, db_path, current_user):
            self.stack.addWidget(page)
            self.pages.append((title, page))

        for index, (title, page) in enumerate(self.pages):
            button = QPushButton(title)
            button.setObjectName("navButton")
            button.setCursor(Qt.PointingHandCursor)
            button.setMinimumHeight(39)
            button.setProperty("active", index == 0)
            button.clicked.connect(lambda checked=False, i=index: self.activateMenu(i))
            side.addWidget(button)
            self.nav_buttons.append(button)

        side.addStretch(1)
        user_label = QLabel("کاربر: " + current_user["DisplayName"])
        user_label.setObjectName("versionLabel")
        user_label.setWordWrap(True)
        user_label.setAlignment(Qt.AlignCenter)
        side.addWidget(user_label)

        if current_user["Role"] == "admin":
            users_button = QPushButton("مدیریت کاربران")
            users_button.setObjectName("navButton")
            users_button.clicked.connect(self.manage_users)
            side.addWidget(users_button)

        switch_button = QPushButton("تغییر کاربر")
        switch_button.setObjectName("navButton")
        switch_button.clicked.connect(self.request_logout)
        side.addWidget(switch_button)

        version = QLabel("HomeLib | نسخه ۱.۳.۲")
        version.setObjectName("versionLabel")
        version.setAlignment(Qt.AlignCenter)
        side.addWidget(version)
        outer.addWidget(sidebar)
        outer.addWidget(self.stack, 1)

        self.setStyleSheet("""
            QWidget#central { background: #071d33; }
            QWidget#sidebar { background: #061c32; border-left: 2px solid #c99a36; }
            QLabel#sideLogo { color:#e7bd62; font-size:15px; font-weight:bold; padding:10px; border-bottom:1px solid #a77c2b; }
            QPushButton#navButton { background:#103452; color:white; border:1px solid #294b65; border-radius:7px; padding:6px 9px; font-size:11px; font-weight:bold; text-align:right; }
            QPushButton#navButton:hover { background:#1b4b6c; border:1px solid #d4a944; }
            QPushButton#navButton[active="true"] { background:#d9aa4b; color:#082039; border:2px solid #f5d68b; }
            QLabel#versionLabel, QLabel#mutedLabel { color:#b8c5d0; font-size:10px; }
            QLabel#pageTitle { color:#f0cf7a; font-size:20px; font-weight:bold; padding:7px; }
            QTableWidget { background:#f8f6f0; alternate-background-color:#e9edf0; color:#172b3d; gridline-color:#c6cdd3; selection-background-color:#d8b35f; selection-color:#14283c; border:1px solid #9eafbd; border-radius:6px; }
            QHeaderView::section { background:#173b58; color:#f4d58b; padding:7px; border:1px solid #38566e; font-weight:bold; }
            QLineEdit, QTextEdit, QComboBox, QSpinBox, QDoubleSpinBox { background:#fff; color:#14283c; border:1px solid #9aabb9; border-radius:5px; padding:6px; }
            QPushButton { color:#f6f2e9; background:#304b64; border:1px solid #50677b; border-radius:6px; padding:7px 10px; }
            QPushButton:hover { background:#42617c; }
            QTabWidget::pane { border:1px solid #526b80; }
            QTabBar::tab { background:#173b58; color:white; padding:8px 14px; }
            QTabBar::tab:selected { background:#d9aa4b; color:#082039; }
            QCheckBox { color:#17334b; }
        """)

    def has_active_reading_session(self):
        for title, page in self.pages:
            if getattr(page, "started_at", None) is not None:
                return True
        return False

    def request_logout(self):
        if self.has_active_reading_session():
            QMessageBox.warning(self, "جلسه مطالعه فعال",
                                "ابتدا جلسه مطالعه را پایان دهید و ذخیره کنید؛ سپس می‌توانید کاربر را تغییر دهید.")
            return
        self.logoutRequested.emit()

    def manage_users(self):
        if self.current_user["Role"] != "admin":
            QMessageBox.warning(self, "دسترسی", "فقط مدیر سیستم می‌تواند حساب‌ها را مدیریت کند.")
            return
        dialog = UsersDialog(self.auth, self.current_user, self)
        dialog.exec_()

    def activateMenu(self, index):
        for i, button in enumerate(self.nav_buttons):
            button.setProperty("active", i == index)
            button.style().unpolish(button)
            button.style().polish(button)
            button.update()
        self.stack.setCurrentIndex(index)
        page = self.stack.currentWidget()
        if page is self.dashboard:
            self.dashboard.refresh_stats()
        elif hasattr(page, "refresh"):
            try:
                page.refresh()
            except TypeError:
                pass

    def closeEvent(self, event):
        if self.has_active_reading_session():
            QMessageBox.warning(self, "جلسه مطالعه فعال",
                                "برای جلوگیری از ازدست‌رفتن زمان مطالعه، ابتدا جلسه را پایان دهید و ذخیره کنید.")
            event.ignore()
            return
        if getattr(self, "allow_logout_close", False):
            event.accept()
            return
        answer = QMessageBox.question(self, "خروج", "از برنامه خارج می‌شوید؟",
                                      QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if answer == QMessageBox.Yes:
            event.accept()
            self.exitRequested.emit()
        else:
            event.ignore()
