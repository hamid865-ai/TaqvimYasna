# -*- coding: utf-8 -*-
from PyQt5.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QStackedWidget, QMessageBox, QDialog, QComboBox, QGroupBox, QFrame, QGraphicsDropShadowEffect)
from PyQt5.QtGui import QColor
from PyQt5.QtCore import Qt, pyqtSignal, QSettings
from ui.dashboard import Dashboard
from ui.pages import build_pages
from ui.auth_dialog import UsersDialog
from ui.theme_manager import THEMES, app_stylesheet
from ui.magic_effects import MagicEffects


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

        theme_label = QLabel("انتخاب ظاهر برنامه")
        theme_label.setAlignment(Qt.AlignCenter)
        side.addWidget(theme_label)
        self.theme_selector = QComboBox()
        for theme_id, theme_info in THEMES.items():
            self.theme_selector.addItem(theme_info["title"], theme_id)
        saved_theme = QSettings("HomeLib", "HomeLib").value("appearance/theme", "classic")
        saved_index = self.theme_selector.findData(saved_theme)
        self.theme_selector.setCurrentIndex(saved_index if saved_index >= 0 else 0)
        self.theme_selector.currentIndexChanged.connect(
            lambda index: self.apply_theme(self.theme_selector.itemData(index))
        )
        side.addWidget(self.theme_selector)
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

        version = QLabel("HomeLib | نسخه ۱.۵.۱")
        version.setObjectName("versionLabel")
        version.setAlignment(Qt.AlignCenter)
        side.addWidget(version)
        outer.addWidget(sidebar)
        outer.addWidget(self.stack, 1)

        self.magic_effects = MagicEffects(self)
        self.apply_theme(self.theme_selector.currentData())


    def apply_theme(self, theme_id):
        """Apply and persist the selected visual theme."""
        if theme_id not in THEMES:
            theme_id = "classic"
        self.current_theme = theme_id
        QSettings("HomeLib", "HomeLib").setValue("appearance/theme", theme_id)
        self.setStyleSheet(app_stylesheet(theme_id))
        self._apply_magic_depth(theme_id == "magic")
        if hasattr(self, "magic_effects"):
            self.magic_effects.set_enabled(theme_id == "magic")
        if hasattr(self, "dashboard"):
            self.dashboard.apply_theme(theme_id)

    def _apply_magic_depth(self, enabled):
        """Give magical-theme cards and controls a subtle raised 3D finish."""
        targets = {"contentCard", "statCard", "quoteCard", "datePanel", "navButton"}
        for widget in self.findChildren(QWidget):
            should_raise = widget.objectName() in targets
            if enabled and should_raise and not widget.property("homelibMagicShadow"):
                effect = QGraphicsDropShadowEffect(widget)
                effect.setBlurRadius(22 if not isinstance(widget, QPushButton) else 13)
                effect.setOffset(0, 5 if not isinstance(widget, QPushButton) else 3)
                effect.setColor(QColor(0, 0, 0, 175))
                widget.setGraphicsEffect(effect)
                widget.setProperty("homelibMagicShadow", True)
            elif not enabled and widget.property("homelibMagicShadow"):
                widget.setGraphicsEffect(None)
                widget.setProperty("homelibMagicShadow", False)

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
            if hasattr(self, "magic_effects"):
                self.magic_effects.shutdown()
            event.accept()
            return
        answer = QMessageBox.question(self, "خروج", "از برنامه خارج می‌شوید؟",
                                      QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if answer == QMessageBox.Yes:
            if hasattr(self, "magic_effects"):
                self.magic_effects.shutdown()
            event.accept()
            self.exitRequested.emit()
        else:
            event.ignore()
