# -*- coding: utf-8 -*-
"""First-run administrator setup, login, and user administration dialogs."""
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QMessageBox, QFormLayout, QTableWidget, QTableWidgetItem, QHeaderView,
    QComboBox
)


class AccountFieldsDialog(QDialog):
    def __init__(self, title, require_username=True, parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(390)
        self.setLayoutDirection(Qt.RightToLeft)
        root = QVBoxLayout(self)
        form = QFormLayout()
        self.username = QLineEdit()
        self.username.setPlaceholderText("حداقل ۳ نویسه")
        self.display_name = QLineEdit()
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.Password)
        self.confirm = QLineEdit()
        self.confirm.setEchoMode(QLineEdit.Password)
        form.addRow("نام کاربری:", self.username)
        form.addRow("نام نمایشی:", self.display_name)
        form.addRow("گذرواژه:", self.password)
        form.addRow("تکرار گذرواژه:", self.confirm)
        root.addLayout(form)
        note = QLabel("گذرواژه حداقل ۶ نویسه باشد. گذرواژه به‌صورت هش‌شده ذخیره می‌شود.")
        note.setWordWrap(True)
        note.setStyleSheet("color:#637789;")
        root.addWidget(note)
        row = QHBoxLayout()
        save = QPushButton("ایجاد حساب")
        cancel = QPushButton("انصراف")
        save.clicked.connect(self.validate_and_accept)
        cancel.clicked.connect(self.reject)
        row.addWidget(save)
        row.addWidget(cancel)
        root.addLayout(row)

    def validate_and_accept(self):
        if len(self.username.text().strip()) < 3:
            QMessageBox.warning(self, "اطلاعات ناقص", "نام کاربری باید حداقل ۳ نویسه باشد.")
            return
        if not self.display_name.text().strip():
            QMessageBox.warning(self, "اطلاعات ناقص", "نام نمایشی را وارد کنید.")
            return
        if len(self.password.text()) < 6:
            QMessageBox.warning(self, "گذرواژه", "گذرواژه باید حداقل ۶ نویسه باشد.")
            return
        if self.password.text() != self.confirm.text():
            QMessageBox.warning(self, "گذرواژه", "تکرار گذرواژه مطابقت ندارد.")
            return
        self.accept()


class FirstAdminDialog(AccountFieldsDialog):
    def __init__(self, parent=None):
        super().__init__("راه‌اندازی اولیه خانه کتاب", parent=parent)
        self.setWindowTitle("ساخت حساب مدیر سیستم")
        self.find_save_button_text()

    def find_save_button_text(self):
        for button in self.findChildren(QPushButton):
            if button.text() == "ایجاد حساب":
                button.setText("ساخت مدیر و شروع برنامه")


class LoginDialog(QDialog):
    def __init__(self, auth, parent=None):
        super().__init__(parent)
        self.auth = auth
        self.user = None
        self.setWindowTitle("ورود به خانه کتاب")
        self.setMinimumWidth(360)
        self.setLayoutDirection(Qt.RightToLeft)
        root = QVBoxLayout(self)
        title = QLabel("خانه کتاب")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size:22pt;font-weight:bold;color:#d6b56d;")
        root.addWidget(title)
        form = QFormLayout()
        self.username = QLineEdit()
        self.username.setPlaceholderText("نام کاربری")
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.Password)
        self.password.returnPressed.connect(self.login)
        form.addRow("نام کاربری:", self.username)
        form.addRow("گذرواژه:", self.password)
        root.addLayout(form)
        row = QHBoxLayout()
        enter = QPushButton("ورود")
        cancel = QPushButton("خروج")
        enter.clicked.connect(self.login)
        cancel.clicked.connect(self.reject)
        row.addWidget(enter)
        row.addWidget(cancel)
        root.addLayout(row)

    def login(self):
        user = self.auth.authenticate(self.username.text(), self.password.text())
        if not user:
            QMessageBox.warning(self, "ورود ناموفق", "نام کاربری یا گذرواژه نادرست است، یا حساب غیرفعال شده است.")
            self.password.clear()
            self.password.setFocus()
            return
        self.user = user
        self.accept()


class UsersDialog(QDialog):
    def __init__(self, auth, current_user, parent=None):
        super().__init__(parent)
        self.auth = auth
        self.current_user = current_user
        self.setWindowTitle("مدیریت حساب‌های کاربری")
        self.setMinimumSize(650, 400)
        self.setLayoutDirection(Qt.RightToLeft)
        root = QVBoxLayout(self)
        title = QLabel("مدیریت کاربران خانه کتاب")
        title.setObjectName("pageTitle")
        root.addWidget(title)
        bar = QHBoxLayout()
        add = QPushButton("ایجاد کاربر جدید")
        toggle = QPushButton("فعال / غیرفعال‌سازی")
        refresh = QPushButton("بازخوانی")
        add.clicked.connect(self.add_user)
        toggle.clicked.connect(self.toggle_user)
        refresh.clicked.connect(self.refresh)
        bar.addWidget(add)
        bar.addWidget(toggle)
        bar.addWidget(refresh)
        root.addLayout(bar)
        self.grid = QTableWidget(0, 5)
        self.grid.setHorizontalHeaderLabels(["شناسه", "نام نمایشی", "نام کاربری", "نقش", "وضعیت"])
        self.grid.setColumnHidden(0, True)
        self.grid.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.grid.setSelectionBehavior(QTableWidget.SelectRows)
        self.grid.setEditTriggers(QTableWidget.NoEditTriggers)
        root.addWidget(self.grid, 1)
        close = QPushButton("بستن")
        close.clicked.connect(self.accept)
        root.addWidget(close)
        self.refresh()

    def refresh(self):
        rows = self.auth.list_users()
        self.grid.setRowCount(len(rows))
        for i, user in enumerate(rows):
            values = [user["UserID"], user["DisplayName"], user["Username"],
                      "مدیر" if user["Role"] == "admin" else "کاربر",
                      "فعال" if user["IsActive"] else "غیرفعال"]
            for j, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                if j == 0:
                    item.setData(Qt.UserRole, user["UserID"])
                self.grid.setItem(i, j, item)

    def add_user(self):
        dialog = AccountFieldsDialog("ایجاد حساب کاربری", parent=self)
        if dialog.exec_() != QDialog.Accepted:
            return
        try:
            self.auth.create_user(dialog.username.text(), dialog.display_name.text(),
                                  dialog.password.text(), "user")
            self.refresh()
            QMessageBox.information(self, "حساب کاربری", "حساب جدید ساخته شد.")
        except Exception as exc:
            QMessageBox.critical(self, "خطا", str(exc))

    def toggle_user(self):
        row = self.grid.currentRow()
        if row < 0:
            QMessageBox.information(self, "انتخاب کاربر", "ابتدا یک کاربر را انتخاب کنید.")
            return
        user_id = self.grid.item(row, 0).data(Qt.UserRole)
        if user_id == self.current_user["UserID"]:
            QMessageBox.warning(self, "محدودیت", "نمی‌توانید حسابی را که با آن وارد شده‌اید غیرفعال کنید.")
            return
        user = next((u for u in self.auth.list_users() if u["UserID"] == user_id), None)
        if not user:
            return
        self.auth.set_active(user_id, not bool(user["IsActive"]))
        self.refresh()
