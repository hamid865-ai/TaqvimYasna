# -*- coding: utf-8 -*-
import sys
import os
import json
import html
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
    QTableWidget, QTableWidgetItem, QPushButton, QLabel, QLineEdit, QTextEdit,
    QComboBox, QFileDialog, QMessageBox, QColorDialog, QInputDialog, QSplitter,
    QAbstractItemView, QFontDialog
)
from PyQt5.QtPrintSupport import QPrinter

APP_DIR = os.path.dirname(os.path.abspath(__file__))
USER_DATA_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "MonthlyPlanner")
if not os.path.isdir(USER_DATA_DIR):
    os.makedirs(USER_DATA_DIR)
DATA_FILE = os.path.join(USER_DATA_DIR, "planner_data.json")
MONTHS = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
          "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"]

THEMES = {
    "سرمه‌ای و طلایی": ("#14283c", "#d6b56d", "#f7f5ef", "#203b54", "#ffffff"),
    "سبز زمردی": ("#123b32", "#d8bd72", "#f4f3e8", "#1d5949", "#ffffff"),
    "مشکی و طلایی": ("#171717", "#d6b34f", "#f7f3e8", "#303030", "#ffffff"),
    "سلطنتی": ("#332044", "#d8b56b", "#fbf6ed", "#513466", "#ffffff"),
    "کودکانه": ("#315b87", "#ffd166", "#fffaf0", "#4d83b5", "#ffffff"),
    "دانش‌آموزی": ("#174a70", "#f2c14e", "#f7fbff", "#28678f", "#ffffff"),
    "دانشجویی": ("#26364a", "#78b7a5", "#f4f7f7", "#3b536d", "#ffffff"),
    "فنی و مهندسی": ("#263238", "#ffb74d", "#f4f6f7", "#455a64", "#ffffff"),
    "کامپیوتری": ("#101c2c", "#00d1b2", "#eaf4f5", "#18344a", "#ffffff"),
    "حقوقی": ("#202c45", "#c5a46d", "#f8f5ef", "#354565", "#ffffff"),
    "اداری": ("#34495e", "#8fb3c9", "#f7f9fb", "#496579", "#ffffff"),
    "گل‌گلی": ("#76516d", "#e8a7b8", "#fff8fa", "#956b89", "#ffffff"),
    "طبیعت": ("#355b3c", "#b6c98b", "#f5f6ed", "#52794f", "#ffffff"),
    "مینیمال": ("#444444", "#aaaaaa", "#ffffff", "#eeeeee", "#222222"),
    "کهکشانی": ("#211b45", "#9d8bff", "#f4f1ff", "#39306b", "#ffffff"),
    "هاگوارتزی": ("#241d31", "#c9a45c", "#f7f0df", "#44334e", "#ffffff"),
    "فیروزه‌ای": ("#155e63", "#e3c36b", "#f0fbfa", "#237b80", "#ffffff"),
    "زرشکی و مسی": ("#542638", "#d18b65", "#fff6f1", "#74384d", "#ffffff"),
    "پاییزی": ("#754324", "#d9a441", "#fff8e9", "#995b2f", "#ffffff"),
    "زمستانی": ("#344c68", "#a9d5e8", "#f5fbff", "#496b8d", "#ffffff"),
}

QUOTES = [
    "موفقیت، حاصل قدم‌های کوچک و پیوسته است.",
    "آنچه امروز می‌کاری، فردا برداشت می‌کنی.",
    "دانایی، چراغ راه زندگی است.",
    "برای رسیدن، باید از نخستین گام آغاز کرد.",
    "نظم، پلی است میان هدف و دستاورد."
]

def default_month():
    return {"mode": "weekly", "title": "", "quote": "", "theme": "سرمه‌ای و طلایی",
            "headers": [], "rows": []}

class MonthPage(QWidget):
    def __init__(self, month, data, parent=None):
        super().__init__(parent)
        self.month = month
        self.data = data or default_month()
        self._build()
        self.load_data()

    def _build(self):
        root = QVBoxLayout(self)
        top = QHBoxLayout()
        top.addWidget(QLabel("سربرگ ماه:"))
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("عنوان دلخواه برای این ماه")
        top.addWidget(self.title_edit, 2)
        top.addWidget(QLabel("تم:"))
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(list(THEMES.keys()))
        top.addWidget(self.theme_combo, 1)
        self.mode_combo = QComboBox()
        self.mode_combo.addItem("برنامه هفتگی", "weekly")
        self.mode_combo.addItem("برنامه روزانه", "daily")
        top.addWidget(self.mode_combo, 1)
        root.addLayout(top)

        quote_row = QHBoxLayout()
        quote_row.addWidget(QLabel("جمله ماه:"))
        self.quote_edit = QLineEdit()
        self.quote_edit.setPlaceholderText("جمله‌ای از بزرگان یا یادداشت انگیزشی")
        quote_row.addWidget(self.quote_edit, 1)
        root.addLayout(quote_row)

        self.table = QTableWidget()
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectItems)
        self.table.setLayoutDirection(Qt.RightToLeft)
        root.addWidget(self.table, 1)

        controls = QHBoxLayout()
        for label, slot in [
            ("افزودن سطر", self.add_row), ("حذف سطر", self.remove_row),
            ("افزودن ستون", self.add_column), ("حذف ستون", self.remove_column)
        ]:
            b = QPushButton(label)
            b.clicked.connect(slot)
            controls.addWidget(b)
        root.addLayout(controls)
        self.mode_combo.currentIndexChanged.connect(self.change_mode)
        self.theme_combo.currentTextChanged.connect(self.apply_theme)

    def load_data(self):
        self.title_edit.setText(self.data.get("title", ""))
        self.quote_edit.setText(self.data.get("quote", ""))
        theme = self.data.get("theme", "سرمه‌ای و طلایی")
        idx = self.theme_combo.findText(theme)
        self.theme_combo.setCurrentIndex(max(0, idx))
        mode = self.data.get("mode", "weekly")
        self.mode_combo.setCurrentIndex(0 if mode == "weekly" else 1)
        headers = self.data.get("headers") or []
        rows = self.data.get("rows") or []
        if headers and rows:
            self.table.setColumnCount(len(headers))
            self.table.setRowCount(len(rows))
            self.table.setHorizontalHeaderLabels(headers)
            for r, row in enumerate(rows):
                for c, value in enumerate(row[:len(headers)]):
                    self.table.setItem(r, c, QTableWidgetItem(str(value)))
        else:
            self.set_default_table(mode)
        self.apply_theme(self.theme_combo.currentText())

    def set_default_table(self, mode):
        if mode == "daily":
            headers = ["فعالیت", "ساعت", "توضیحات"]
            rows = 31
        else:
            headers = ["روز / ساعت", "۸ تا ۱۰", "۱۰ تا ۱۲", "۱۲ تا ۱۴", "۱۴ تا ۱۶"]
            rows = 7
        self.table.clear()
        self.table.setColumnCount(len(headers))
        self.table.setRowCount(rows)
        self.table.setHorizontalHeaderLabels(headers)
        if mode == "weekly":
            days = ["شنبه", "یکشنبه", "دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه"]
            for i, day in enumerate(days):
                self.table.setItem(i, 0, QTableWidgetItem(day))
        else:
            for i in range(rows):
                self.table.setItem(i, 0, QTableWidgetItem(str(i + 1)))
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.resizeColumnsToContents()

    def change_mode(self):
        mode = self.mode_combo.currentData()
        self.set_default_table(mode)

    def apply_theme(self, name):
        p = THEMES.get(name, THEMES["سرمه‌ای و طلایی"])
        dark, accent, paper, panel, text = p
        self.setStyleSheet("""
            QWidget { background: %s; color: %s; }
            QLineEdit, QComboBox, QTableWidget { background: %s; color: #20252b; border: 1px solid %s; padding: 5px; }
            QHeaderView::section { background: %s; color: %s; padding: 7px; border: 1px solid %s; font-weight: bold; }
            QPushButton { background: %s; color: %s; border: 1px solid %s; border-radius: 6px; padding: 7px 12px; }
            QPushButton:hover { background: %s; }
        """ % (dark, text, paper, accent, panel, text, accent, panel, text, accent, dark))

    def add_row(self):
        self.table.insertRow(self.table.rowCount())

    def remove_row(self):
        r = self.table.currentRow()
        if r >= 0:
            self.table.removeRow(r)

    def add_column(self):
        c = self.table.columnCount()
        self.table.insertColumn(c)
        self.table.setHorizontalHeaderItem(c, QTableWidgetItem("عنوان ستون"))

    def remove_column(self):
        c = self.table.currentColumn()
        if c >= 0 and self.table.columnCount() > 1:
            self.table.removeColumn(c)

    def get_data(self):
        headers = []
        for c in range(self.table.columnCount()):
            item = self.table.horizontalHeaderItem(c)
            headers.append(item.text() if item else "")
        rows = []
        for r in range(self.table.rowCount()):
            row = []
            for c in range(self.table.columnCount()):
                item = self.table.item(r, c)
                row.append(item.text() if item else "")
            rows.append(row)
        return {"mode": self.mode_combo.currentData(), "title": self.title_edit.text(),
                "quote": self.quote_edit.text(), "theme": self.theme_combo.currentText(),
                "headers": headers, "rows": rows}

    def export_html(self):
        d = self.get_data()
        p = THEMES.get(d["theme"], THEMES["سرمه‌ای و طلایی"])
        dark, accent, paper, panel, text = p
        title = html.escape(d["title"] or self.month)
        quote = html.escape(d["quote"])
        headers = "".join("<th>%s</th>" % html.escape(x) for x in d["headers"])
        body = ""
        for row in d["rows"]:
            body += "<tr>" + "".join("<td>%s</td>" % html.escape(x) for x in row) + "</tr>"
        return """<!doctype html><html><head><meta charset="utf-8"><style>
        @page { size: A4 landscape; margin: 14mm; }
        body { direction: rtl; font-family: Tahoma, sans-serif; color: #222; background: %s; }
        .frame { border: 5px double %s; padding: 16px; min-height: 170mm; }
        h1 { text-align:center; color:%s; font-size:22pt; }
        .quote { text-align:center; color:%s; margin:10px 0 18px; }
        table { border-collapse:collapse; width:100%%; direction:rtl; }
        th { background:%s; color:%s; padding:9px; border:1px solid %s; }
        td { border:1px solid %s; padding:9px; height:25px; text-align:center; }
        tr:nth-child(even) { background:#f0f0f0; }
        .foot { text-align:center; margin-top:14px; color:#777; font-size:9pt; }
        </style></head><body><div class="frame"><h1>%s</h1><div class="quote">%s</div>
        <table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>
        <div class="foot">برنامه‌ریز ماهانه</div></div></body></html>""" % (
            paper, accent, dark, dark, panel, text, accent, accent, title, quote, headers, body)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("برنامه‌ریز ماهانه | Monthly Planner")
        self.resize(1250, 820)
        self.setMinimumSize(900, 600)
        self.pages = []
        self.tabs = QTabWidget()
        self.tabs.setLayoutDirection(Qt.RightToLeft)
        self.setCentralWidget(self.tabs)
        saved = self.read_data()
        for month in MONTHS:
            page = MonthPage(month, saved.get(month, default_month()))
            self.pages.append(page)
            self.tabs.addTab(page, month)
        self.make_toolbar()
        self.statusBar().showMessage("اطلاعات هر ماه به‌صورت مستقل ذخیره می‌شود.")

    def make_toolbar(self):
        bar = self.addToolBar("ابزارها")
        bar.setMovable(False)
        actions = [
            ("ذخیره", self.save_data), ("خروجی PDF ماه", self.export_pdf),
            ("خروجی PDF سال", self.export_all_pdf), ("انتخاب فونت", self.choose_font),
            ("رنگ دلخواه", self.custom_color)
        ]
        for label, fn in actions:
            b = QPushButton(label)
            b.clicked.connect(fn)
            bar.addWidget(b)

    def read_data(self):
        try:
            if os.path.exists(DATA_FILE):
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    return data if isinstance(data, dict) else {}
        except Exception:
            pass
        return {}

    def save_data(self):
        data = {p.month: p.get_data() for p in self.pages}
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            self.statusBar().showMessage("اطلاعات با موفقیت ذخیره شد.", 4000)
        except Exception as e:
            QMessageBox.critical(self, "خطا", "ذخیره اطلاعات انجام نشد:\n" + str(e))

    def export_page(self, page, path):
        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(path)
        printer.setPageSize(QPrinter.A4)
        printer.setOrientation(QPrinter.Landscape)
        from PyQt5.QtGui import QTextDocument
        doc = QTextDocument()
        doc.setDefaultFont(QFont("Tahoma", 9))
        doc.setHtml(page.export_html())
        doc.print_(printer)

    def export_pdf(self):
        page = self.pages[self.tabs.currentIndex()]
        path, _ = QFileDialog.getSaveFileName(self, "ذخیره PDF", page.month + ".pdf", "PDF (*.pdf)")
        if path:
            try:
                self.save_data()
                self.export_page(page, path)
                QMessageBox.information(self, "انجام شد", "فایل PDF ساخته شد.")
            except Exception as e:
                QMessageBox.critical(self, "خطا", str(e))

    def export_all_pdf(self):
        folder = QFileDialog.getExistingDirectory(self, "انتخاب پوشه خروجی")
        if not folder:
            return
        try:
            self.save_data()
            for page in self.pages:
                self.export_page(page, os.path.join(folder, page.month + ".pdf"))
            QMessageBox.information(self, "انجام شد", "PDF هر ۱۲ ماه در پوشه انتخابی ذخیره شد.")
        except Exception as e:
            QMessageBox.critical(self, "خطا", str(e))

    def choose_font(self):
        font, ok = QFontDialog.getFont(QApplication.font(), self, "انتخاب فونت")
        if ok:
            QApplication.setFont(font)
            self.statusBar().showMessage("فونت برنامه تغییر کرد.", 3000)

    def custom_color(self):
        color = QColorDialog.getColor(QColor("#d6b56d"), self, "انتخاب رنگ زمینه")
        if color.isValid():
            self.setStyleSheet("QMainWindow { background: %s; }" % color.name())

    def closeEvent(self, event):
        self.save_data()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("MonthlyPlanner")
    app.setLayoutDirection(Qt.RightToLeft)
    app.setFont(QFont("Tahoma", 9))
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
