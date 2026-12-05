
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QLabel, QStackedWidget
)
from PyQt5.QtCore import Qt

from ui.dashboard import Dashboard


class MainWindow(QMainWindow):
    def __init__(self, database):
        super().__init__()

        self.database = database
        self.nav_buttons = []

        self.setWindowTitle("کتابخانه شخصی من | My Home Library")
        self.resize(1280, 820)
        self.setMinimumSize(960, 650)

        central = QWidget()
        central.setObjectName("central")
        self.setCentralWidget(central)

        outer = QHBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # جهت چیدمان: منو در سمت راست
        outer.setDirection(QHBoxLayout.RightToLeft)

        # نوار کناری
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)

        side = QVBoxLayout(sidebar)
        side.setContentsMargins(14, 24, 14, 18)
        side.setSpacing(10)

        # لوگو
        logo = QLabel("📖\nMy Home Library\nکتابخانه من")
        logo.setObjectName("sideLogo")
        logo.setAlignment(Qt.AlignCenter)
        side.addWidget(logo)

        side.addSpacing(18)

        # صفحات برنامه
        self.stack = QStackedWidget()

        self.dashboard = Dashboard(database)
        self.stack.addWidget(self.dashboard)

        nav_items = [
            "داشبورد",
            "مدیریت کتاب‌ها",
            "نویسندگان و مترجمان",
            "دسته‌بندی و قفسه‌ها",
            "اشخاص",
            "امانت کتاب",
            "مدیریت مطالعه",
            "جستجوی پیشرفته",
            "گزارش‌ها",
            "تنظیمات"
        ]

        for index, name in enumerate(nav_items):

            button = QPushButton(name)
            button.setObjectName("navButton")
            button.setCursor(Qt.PointingHandCursor)
            button.setMinimumHeight(48)

            if index == 0:
                button.setProperty("active", True)
                button.clicked.connect(
                    lambda checked=False, i=index:
                    self.activateMenu(i)
                )
            else:
                button.setProperty("active", False)
                button.setEnabled(False)
                button.setToolTip(
                    "این بخش در مراحل بعدی توسعه فعال می‌شود."
                )

            self.nav_buttons.append(button)
            side.addWidget(button)

        side.addStretch(1)

        version = QLabel("نسخه آغازین ۱.۰")
        version.setObjectName("versionLabel")
        version.setAlignment(Qt.AlignCenter)
        side.addWidget(version)

        # منو سمت راست، محتوای برنامه سمت چپ
        outer.addWidget(sidebar)
        outer.addWidget(self.stack, 1)

        # ظاهر کلی
        self.setStyleSheet("""
            QWidget#central {
                background-color: #071d33;
            }

            QWidget#sidebar {
                background-color: #061c32;
                border-left: 2px solid #c99a36;
            }

            QLabel#sideLogo {
                color: #e7bd62;
                font-size: 19px;
                font-weight: bold;
                padding: 15px;
                border-bottom: 1px solid #a77c2b;
            }

            QPushButton#navButton {
                background-color: #103452;
                color: white;
                border: 1px solid #41617b;
                border-radius: 10px;
                padding: 10px;
                font-size: 14px;
                font-weight: bold;
                text-align: right;
            }

            QPushButton#navButton:hover {
                background-color: #1b4b6c;
                border: 1px solid #d4a944;
            }

            QPushButton#navButton[active="true"] {
                background-color: #d9aa4b;
                color: #082039;
                border: 2px solid #f5d68b;
                font-weight: bold;
            }

            QPushButton#navButton:disabled {
                color: #9aabb9;
                background-color: #102b42;
                border: 1px solid #29445a;
            }

            QLabel#versionLabel {
                color: #b8a06e;
                font-size: 11px;
            }
        """)

    def activateMenu(self, index):

        for i, button in enumerate(self.nav_buttons):
            button.setProperty("active", i == index)

            button.style().unpolish(button)
            button.style().polish(button)
            button.update()

        self.stack.setCurrentIndex(index)
