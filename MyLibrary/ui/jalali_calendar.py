# -*- coding: utf-8 -*-
"""Persian (Jalali) date picker. Dates are stored internally as Gregorian QDate."""
from PyQt5.QtCore import Qt, QDate, pyqtSignal
from PyQt5.QtWidgets import (QWidget, QHBoxLayout, QLineEdit, QToolButton, QDialog,
                             QVBoxLayout, QHBoxLayout as HBox, QGridLayout, QLabel,
                             QPushButton)


def gregorian_to_jalali(gy, gm, gd):
    g_days = [0,31,59,90,120,151,181,212,243,273,304,334]
    gy2 = gy - 1600
    days = 365*gy2 + (gy2+3)//4 - (gy2+99)//100 + (gy2+399)//400 + (gd - 1) + g_days[gm-1]
    if gm > 2 and ((gy%4 == 0 and gy%100 != 0) or gy%400 == 0):
        days += 1
    days -= 79
    jy = 979 + 33*(days//12053)
    days %= 12053
    jy += 4*(days//1461)
    days %= 1461
    if days > 365:
        jy += (days-1)//365
        days = (days-1)%365
    if days < 186:
        return jy, 1 + days//31, 1 + days%31
    return jy, 7 + (days-186)//30, 1 + (days-186)%30


def jalali_to_gregorian(jy, jm, jd):
    jy += 1595
    days = -355668 + 365*jy + (jy//33)*8 + ((jy%33+3)//4) + (jd - 1)
    days += (jm-1)*31 if jm < 7 else 186 + (jm-7)*30
    gy = 400*(days//146097)
    days %= 146097
    if days > 36524:
        gy += 100*((days-1)//36524)
        days = (days-1)%36524
        if days >= 365:
            days += 1
    gy += 4*(days//1461)
    days %= 1461
    if days > 365:
        gy += (days-1)//365
        days = (days-1)%365
    gd = days + 1
    leap = (gy%4 == 0 and gy%100 != 0) or gy%400 == 0
    month_days = [31,29 if leap else 28,31,30,31,30,31,31,30,31,30,31]
    gm = 1
    while gm <= 12 and gd > month_days[gm-1]:
        gd -= month_days[gm-1]
        gm += 1
    return QDate(gy, gm, gd)


_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
_MONTHS = ["فروردین","اردیبهشت","خرداد","تیر","مرداد","شهریور",
           "مهر","آبان","آذر","دی","بهمن","اسفند"]
_WEEKDAYS = ["شنبه","یکشنبه","دوشنبه","سه‌شنبه","چهارشنبه","پنجشنبه","جمعه"]


def fa(value):
    return str(value).translate(_DIGITS)


class JalaliCalendarDialog(QDialog):
    def __init__(self, selected_date, parent=None):
        super().__init__(parent)
        self.setWindowTitle("انتخاب تاریخ شمسی")
        self.setLayoutDirection(Qt.RightToLeft)
        self.selected = selected_date if selected_date.isValid() else QDate.currentDate()
        self.view_year, self.view_month, _ = gregorian_to_jalali(
            self.selected.year(), self.selected.month(), self.selected.day())
        self.setMinimumWidth(390)
        self.setFixedWidth(390)
        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)
        nav = HBox()
        self.prev_button = QToolButton(); self.prev_button.setText("ماه قبل")
        self.next_button = QToolButton(); self.next_button.setText("ماه بعد")
        self.month_label = QLabel(); self.month_label.setAlignment(Qt.AlignCenter)
        nav.addWidget(self.prev_button); nav.addWidget(self.month_label, 1); nav.addWidget(self.next_button)
        root.addLayout(nav)
        # Keep the calendar grid inside an LTR host widget. QGridLayout itself
        # has no setLayoutDirection() method; setting direction on its QWidget
        # prevents Qt from mirroring our explicitly calculated column positions.
        self.grid_host = QWidget(self)
        self.grid_host.setLayoutDirection(Qt.LeftToRight)
        self.grid = QGridLayout(self.grid_host)
        self.grid.setContentsMargins(4, 4, 4, 4)
        self.grid.setHorizontalSpacing(5)
        self.grid.setVerticalSpacing(5)
        root.addWidget(self.grid_host)
        self.today_button = QPushButton("رفتن به امروز")
        root.addWidget(self.today_button)
        self.prev_button.clicked.connect(lambda: self.change_month(-1))
        self.next_button.clicked.connect(lambda: self.change_month(1))
        self.today_button.clicked.connect(self.go_today)
        self.render()

    def change_month(self, delta):
        self.view_month += delta
        if self.view_month < 1:
            self.view_month = 12; self.view_year -= 1
        elif self.view_month > 12:
            self.view_month = 1; self.view_year += 1
        self.render()

    def go_today(self):
        self.selected = QDate.currentDate()
        self.view_year, self.view_month, _ = gregorian_to_jalali(
            self.selected.year(), self.selected.month(), self.selected.day())
        self.render()

    def render(self):
        while self.grid.count():
            item = self.grid.takeAt(0)
            widget = item.widget()
            if widget: widget.deleteLater()
        self.month_label.setText("%s %s" % (_MONTHS[self.view_month-1], fa(self.view_year)))
        for weekday_index, day_name in enumerate(_WEEKDAYS):
            col = 6 - weekday_index
            label = QLabel(day_name); label.setAlignment(Qt.AlignCenter)
            label.setMinimumSize(48, 32)
            label.setStyleSheet("font-family: Tahoma; font-size: 10pt; font-weight: bold;")
            self.grid.addWidget(label, 0, col)
        first = jalali_to_gregorian(self.view_year, self.view_month, 1)
        # Qt: Monday=1..Sunday=7; Persian week starts Saturday.
        offset = (first.dayOfWeek() + 1) % 7
        if self.view_month <= 6:
            count = 31
        elif self.view_month <= 11:
            count = 30
        else:
            next_year = jalali_to_gregorian(self.view_year+1, 1, 1)
            this_year = jalali_to_gregorian(self.view_year, 1, 1)
            count = this_year.daysTo(next_year) - 336
        for day in range(1, count+1):
            weekday_index = (offset + day - 1) % 7
            col = 6 - weekday_index
            row = (offset + day - 1) // 7 + 1
            date = jalali_to_gregorian(self.view_year, self.view_month, day)
            if not date.isValid():
                continue
            button = QPushButton(fa(day))
            button.setFixedSize(48, 42)
            button.setMinimumSize(48, 42)
            button.setMaximumSize(48, 42)
            if date == QDate.currentDate():
                button.setStyleSheet("background:#D6B56D;color:#14283C;border:2px solid #14283C;font-weight:bold;border-radius:6px;")
            elif date == self.selected:
                button.setStyleSheet("background:#203B54;color:#F7F5EF;border:2px solid #D6B56D;border-radius:6px;")
            else:
                button.setStyleSheet("border:1px solid #aeb8c2;border-radius:6px;")
            button.setStyleSheet(button.styleSheet() + "font-family: Tahoma; font-size: 12pt; font-weight: bold;")
            button.clicked.connect(lambda checked=False, d=date: self.choose(d))
            self.grid.addWidget(button, row, col)

    def choose(self, date):
        # Never close the picker with an invalid Qt date.
        if not isinstance(date, QDate) or not date.isValid():
            return
        self.selected = QDate(date)
        self.accept()


class JalaliDateEdit(QWidget):
    """QDateEdit-compatible widget with a Jalali display and Gregorian QDate API."""
    dateChanged = pyqtSignal(QDate)
    def __init__(self, parent=None):
        super().__init__(parent)
        self._date = QDate.currentDate()
        self._minimum = QDate(1900, 1, 1)
        self._special = ""
        self._popup = True
        self.setLayoutDirection(Qt.RightToLeft)
        row = QHBoxLayout(self); row.setContentsMargins(0,0,0,0); row.setSpacing(3)
        self.line_edit = QLineEdit(); self.line_edit.setReadOnly(True)
        self.line_edit.setAlignment(Qt.AlignCenter)
        self.line_edit.setStyleSheet("font-family: Tahoma; font-size: 11pt; font-weight: bold;")
        self.button = QToolButton(); self.button.setText("▾"); self.button.setFixedWidth(28)
        row.addWidget(self.line_edit, 1); row.addWidget(self.button)
        self.button.clicked.connect(self.open_calendar)
        self._refresh()

    def setCalendarPopup(self, enabled): self._popup = bool(enabled)
    def setDisplayFormat(self, fmt): pass
    def setMinimumDate(self, date): self._minimum = date
    def minimumDate(self): return self._minimum
    def date(self): return self._date
    def setDate(self, date):
        if date and date.isValid():
            self._date = date
            self._refresh()
            self.dateChanged.emit(date)
    def setSpecialValueText(self, text):
        self._special = text
        self._refresh()
    def setMinimumHeight(self, value):
        super().setMinimumHeight(value); self.line_edit.setMinimumHeight(max(22,value-4))
    def setMaximumHeight(self, value):
        super().setMaximumHeight(value); self.line_edit.setMaximumHeight(max(22,value-4))
    def setFocus(self, *args):
        self.line_edit.setFocus(*args)
    def _refresh(self):
        if self._special and self._date == self._minimum:
            self.line_edit.setText(self._special)
        else:
            y,m,d = gregorian_to_jalali(self._date.year(),self._date.month(),self._date.day())
            self.line_edit.setText("%s/%s/%s" % (fa(y),fa("%02d"%m),fa("%02d"%d)))
    def open_calendar(self):
        try:
            initial = self._date if self._date.isValid() else QDate.currentDate()
            if self._special and self._date == self._minimum:
                initial = QDate.currentDate()
            dialog = JalaliCalendarDialog(initial, self)
            if dialog.exec_() == QDialog.Accepted:
                chosen = dialog.selected
                if isinstance(chosen, QDate) and chosen.isValid():
                    self.setDate(QDate(chosen))
        except Exception as exc:
            # Keep a date-picker error from terminating the whole application.
            from PyQt5.QtWidgets import QMessageBox
            QMessageBox.critical(self, "خطا در انتخاب تاریخ", str(exc))
