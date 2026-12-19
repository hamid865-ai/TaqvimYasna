# -*- coding: utf-8 -*-
from PyQt5.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QStackedWidget, QMessageBox, QDialog, QComboBox, QGroupBox, QFrame, QGraphicsDropShadowEffect, QScrollArea, QSizePolicy, QToolButton, QButtonGroup)
from PyQt5.QtGui import QColor
from PyQt5.QtCore import Qt, pyqtSignal, QSettings
from ui.dashboard import Dashboard
from ui.pages import build_pages
from ui.auth_dialog import UsersDialog
from ui.theme_manager import THEMES, app_stylesheet
from ui.magic_effects import MagicEffects


class NavGroupHeader(QWidget):
    toggled = pyqtSignal(bool)
    def __init__(self, title, parent=None):
        super().__init__(parent)
        self.setObjectName("navGroupHeader")
        self.setLayoutDirection(Qt.LeftToRight)
        self._checked = False
        row = QHBoxLayout(self)
        row.setContentsMargins(8, 2, 8, 2)
        row.setSpacing(8)
        self.arrow = QToolButton()
        self.arrow.setObjectName("navGroupArrow")
        self.arrow.setAutoRaise(True)
        self.arrow.setArrowType(Qt.RightArrow)
        self.arrow.setFixedSize(24, 26)
        self.label = QLabel(title)
        self.label.setObjectName("navGroupText")
        # Keep the header row left-to-right so the arrow stays at the left,
        # while forcing the title to the physical right edge of the full row.
        self.label.setLayoutDirection(Qt.LeftToRight)
        self.label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.label.setContentsMargins(0, 0, 2, 0)
        self.label.setTextInteractionFlags(Qt.NoTextInteraction)
        row.addWidget(self.arrow, 0, Qt.AlignLeft)
        row.addWidget(self.label, 1, Qt.AlignVCenter)
        self.arrow.clicked.connect(self.toggle)
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(36)
        self.setMaximumHeight(36)
    def toggle(self):
        self.setChecked(not self._checked)
        self.toggled.emit(self._checked)
    def setChecked(self, checked):
        self._checked = bool(checked)
        self.setProperty("checked", self._checked)
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()
    def setArrowType(self, arrow_type):
        self.arrow.setArrowType(arrow_type)
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.toggle()
            event.accept()
        else:
            super().mousePressEvent(event)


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
        self.dashboard = Dashboard(database, current_user=current_user)
        self.stack.addWidget(self.dashboard)
        self.pages = [("داشبورد", self.dashboard)]
        for title, page in build_pages(database, db_path, current_user):
            self.stack.addWidget(page)
            self.pages.append((title, page))
        self.dashboard.magicGroupSelected.connect(self.open_magic_group)
        for page_title, page in self.pages:
            if page_title == "امانت کتاب":
                page.on_change = self.dashboard.refresh_stats
                break

        # Navigation is scrollable; account controls stay in a separate,
        # fixed footer so long menus cannot push the user section around.
        nav_scroll = QScrollArea()
        nav_scroll.setObjectName("navScroll")
        nav_scroll.setWidgetResizable(True)
        nav_scroll.setFrameShape(QFrame.NoFrame)
        nav_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        nav_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        nav_scroll.setViewportMargins(0, 0, 0, 0)
        nav_content = QWidget()
        nav_content.setObjectName("navContent")
        nav_layout = QVBoxLayout(nav_content)
        nav_layout.setContentsMargins(0, 4, 0, 4)
        nav_layout.setSpacing(7)

        # Keep the dashboard visible and organize the remaining pages
        # into compact, collapsible accordion groups.
        dashboard_title, dashboard_page = self.pages[0]
        self.nav_button_group = QButtonGroup(self)
        self.nav_button_group.setExclusive(True)
        dashboard_button = QPushButton(dashboard_title)
        dashboard_button.setObjectName("navButton")
        dashboard_button.setCheckable(True)
        dashboard_button.setChecked(True)
        self.nav_button_group.addButton(dashboard_button)
        dashboard_button.setLayoutDirection(Qt.LeftToRight)
        dashboard_button.setStyleSheet("text-align: right; padding-right: 14px;")
        dashboard_button.setCursor(Qt.PointingHandCursor)
        dashboard_button.setMinimumHeight(41)
        dashboard_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        dashboard_button.setProperty("active", True)
        dashboard_button.setProperty("pageIndex", 0)
        dashboard_button.clicked.connect(lambda checked=False: self.activateMenu(0))
        nav_layout.addWidget(dashboard_button)
        self.nav_buttons.append(dashboard_button)

        groups = [
            ("کتابخانه و اطلاعات پایه", ["مدیریت کتاب‌ها", "نویسندگان و مترجمان", "دسته‌بندی و قفسه‌ها", "اشخاص"]),
            ("امانت و پیگیری", ["امانت کتاب", "یادآوری‌ها"]),
            ("مطالعه و ارزیابی", ["مدیریت مطالعه", "نقد و امتیاز کتاب‌ها", "آمار و رتبه‌بندی", "قرعه‌کشی کتاب"]),
            ("جستجو و ابزارها", ["جستجوی پیشرفته", "گزارش‌ها", "سخن‌های کتابخانه", "تنظیمات"]),
        ]
        page_indices = {title: i for i, (title, page) in enumerate(self.pages)}
        self.nav_groups = []
        for group_title, page_titles in groups:
            header = NavGroupHeader(group_title)
            header.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            header.setArrowType(Qt.RightArrow)
            header.setChecked(False)

            group_box = QFrame()
            group_box.setObjectName("navGroupPanel")
            group_box.setVisible(False)
            group_layout = QVBoxLayout(group_box)
            group_layout.setContentsMargins(4, 4, 4, 4)
            group_layout.setSpacing(3)

            for page_title in page_titles:
                if page_title not in page_indices:
                    continue
                index = page_indices[page_title]
                button = QPushButton(page_title)
                button.setObjectName("navButton")
                button.setCheckable(True)
                self.nav_button_group.addButton(button)
                button.setLayoutDirection(Qt.LeftToRight)
                button.setStyleSheet("text-align: right; padding-right: 14px;")
                button.setCursor(Qt.PointingHandCursor)
                button.setMinimumHeight(34)
                button.setMaximumHeight(36)
                button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
                button.setProperty("active", False)
                button.setProperty("pageIndex", index)
                button.clicked.connect(lambda checked=False, i=index: self.activateMenu(i))
                group_layout.addWidget(button)
                self.nav_buttons.append(button)

            def make_toggle(selected_header, selected_panel):
                def toggle(checked):
                    for other_header, other_panel in self.nav_groups:
                        if other_header is not selected_header:
                            other_header.setChecked(False)
                            other_header.setArrowType(Qt.RightArrow)
                            other_panel.setVisible(False)
                    selected_panel.setVisible(checked)
                    selected_header.setArrowType(Qt.DownArrow if checked else Qt.RightArrow)
                return toggle

            header.toggled.connect(make_toggle(header, group_box))
            self.nav_groups.append((header, group_box))
            nav_layout.addWidget(header)
            nav_layout.addWidget(group_box)

        nav_layout.addStretch(1)
        nav_scroll.setWidget(nav_content)
        side.addWidget(nav_scroll, 1)

        account_panel = QFrame()
        account_panel.setObjectName("accountPanel")
        account_layout = QVBoxLayout(account_panel)
        account_layout.setContentsMargins(8, 9, 8, 9)
        account_layout.setSpacing(6)

        user_label = QLabel("👤  " + current_user["DisplayName"])
        user_label.setObjectName("accountName")
        user_label.setWordWrap(True)
        user_label.setAlignment(Qt.AlignCenter)
        account_layout.addWidget(user_label)

        if current_user["Role"] == "admin":
            users_button = QPushButton("مدیریت کاربران")
            users_button.setObjectName("navButton")
            users_button.setLayoutDirection(Qt.LeftToRight)
            users_button.setStyleSheet("text-align: right; padding-right: 14px;")
            users_button.setMinimumHeight(36)
            users_button.clicked.connect(self.manage_users)
            account_layout.addWidget(users_button)

        switch_button = QPushButton("تغییر کاربر")
        switch_button.setObjectName("navButton")
        switch_button.setLayoutDirection(Qt.LeftToRight)
        switch_button.setStyleSheet("text-align: right; padding-right: 14px;")
        switch_button.setMinimumHeight(36)
        switch_button.clicked.connect(self.request_logout)
        account_layout.addWidget(switch_button)
        side.addWidget(account_panel)

        version = QLabel("HomeLib | نسخه ۱.۶.۳")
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

    def open_magic_group(self, group_title):
        """Open the first page in the selected dashboard wheel category."""
        page_titles = {
            "کتابخانه و اطلاعات پایه": "مدیریت کتاب‌ها",
            "امانت و پیگیری": "امانت کتاب",
            "مطالعه و ارزیابی": "مدیریت مطالعه",
            "جستجو و ابزارها": "جستجوی پیشرفته",
        }
        target = page_titles.get(group_title)
        for index, (title, page) in enumerate(self.pages):
            if title == target:
                self.activateMenu(index)
                return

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
        for button in self.nav_buttons:
            active = int(button.property("pageIndex")) == int(index)
            button.setChecked(active)
            button.setProperty("active", "true" if active else "false")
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
