# -*- coding: utf-8 -*-
import sys, os, json, html
from PyQt5.QtCore import Qt, QUrl
from PyQt5.QtGui import QFont, QColor, QIcon, QPainter, QPen, QBrush, QTextDocument
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
    QTableWidget, QTableWidgetItem, QPushButton, QLabel, QLineEdit, QTextEdit,
    QComboBox, QFileDialog, QMessageBox, QColorDialog, QInputDialog, QAbstractItemView,
    QFontDialog, QToolBar, QDialog, QGridLayout, QFrame, QScrollArea,
    QSlider, QStyle, QStyleOptionSlider
)
from PyQt5.QtPrintSupport import QPrinter
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent

APP_DIR = os.path.dirname(os.path.abspath(__file__))
USER_DATA_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "MonthlyPlanner")
if not os.path.isdir(USER_DATA_DIR):
    os.makedirs(USER_DATA_DIR)
DATA_FILE = os.path.join(USER_DATA_DIR, "planner_data.json")
MONTHS = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور", "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"]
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
QUOTES = ["موفقیت، حاصل قدم‌های کوچک و پیوسته است.", "آنچه امروز می‌کاری، فردا برداشت می‌کنی.",
          "دانایی، چراغ راه زندگی است.", "برای رسیدن، باید از نخستین گام آغاز کرد.",
          "نظم، پلی است میان هدف و دستاورد."]
TEMPLATE_STYLES = [
    ("کلاسیک طلایی", "#14283c", "#d6b56d", "#fbf7ed", "classic"),
    ("باغ بهاری", "#315b43", "#b8cf91", "#f7faef", "floral"),
    ("آسمان آبی", "#244c70", "#8fc7e8", "#f2f9ff", "sky"),
    ("رز صورتی", "#75465e", "#e7a5bc", "#fff5f8", "floral"),
    ("شب کهکشانی", "#211b45", "#a99aff", "#f7f4ff", "stars"),
    ("هاگوارتز", "#30223b", "#c9a45c", "#faf1df", "classic"),
    ("جنگل", "#234b39", "#9abf78", "#f4f8ed", "leaves"),
    ("مینیمال", "#444444", "#aaaaaa", "#ffffff", "minimal"),
    ("مرمر", "#35485a", "#b8c5d0", "#f6f8fa", "marble"),
    ("زرشکی", "#5a263b", "#d28b68", "#fff7f2", "classic"),
    ("اقیانوس", "#155e68", "#78c8ca", "#effafa", "waves"),
    ("پاییزی", "#754324", "#d9a441", "#fff6e6", "leaves"),
    ("زمستانی", "#344c68", "#a9d5e8", "#f3faff", "snow"),
    ("هندسی", "#283747", "#e0a84e", "#f7f5ef", "geometric"),
    ("دفتر مشق", "#31506b", "#d3b36c", "#fffdf5", "lines"),
    ("کاغذ کهنه", "#604b32", "#b8955b", "#f4e8cc", "paper"),
    ("فیروزه‌ای", "#155e63", "#e3c36b", "#f0fbfa", "waves"),
    ("شب یلدا", "#4b2035", "#c9a45c", "#fff5eb", "pomegranate"),
    ("آرامش سبز", "#49604b", "#d4c88a", "#f8f8ed", "leaves"),
    ("مدرن", "#202b38", "#ef9f68", "#f5f7fa", "geometric"),
]

class TemplateGallery(QDialog):
    def __init__(self, selected, parent=None):
        super().__init__(parent)
        self.setWindowTitle("گالری قالب‌های خروجی پلنر")
        self.resize(900, 650)
        self.selected = selected
        root = QVBoxLayout(self)
        intro = QLabel("قالب دلخواه را انتخاب کن؛ روی هر طرح کلیک کن تا پیش‌نمایش بزرگ آن را ببینی.")
        intro.setAlignment(Qt.AlignCenter)
        root.addWidget(intro)
        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        holder = QWidget(); grid = QGridLayout(holder); grid.setSpacing(12)
        for i, item in enumerate(TEMPLATE_STYLES):
            name = item[0]
            card = QFrame(); card.setFrameShape(QFrame.StyledPanel)
            lay = QVBoxLayout(card)
            preview = TemplatePreview(item); lay.addWidget(preview)
            label = QLabel(name); label.setAlignment(Qt.AlignCenter); lay.addWidget(label)
            btn = QPushButton("پیش‌نمایش و انتخاب")
            btn.clicked.connect(lambda checked=False, n=name: self.choose(n))
            lay.addWidget(btn)
            grid.addWidget(card, i // 4, i % 4)
        scroll.setWidget(holder); root.addWidget(scroll)
        self.setStyleSheet("QDialog{background:#edf1f5;} QFrame{background:white;border:1px solid #cbd5e1;border-radius:9px;} QPushButton{background:#203b54;color:white;padding:7px;border-radius:5px;}")

    def choose(self, name):
        style = next(x for x in TEMPLATE_STYLES if x[0] == name)
        preview = TemplatePreview(style, large=True, parent=self)
        preview.setWindowTitle("پیش‌نمایش قالب: " + name)
        preview.resize(560, 420)
        preview.show()
        answer = QMessageBox.question(self, "انتخاب قالب", "قالب «%s» برای خروجی انتخاب شود؟" % name,
                                      QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)
        if answer == QMessageBox.Yes:
            self.selected = name
            self.accept()

class TemplatePreview(QWidget):
    def __init__(self, style, large=False, parent=None):
        super().__init__(parent); self.style_data = style; self.large = large
        self.setMinimumSize(250 if large else 170, 270 if large else 150)
        self.setMaximumHeight(300 if large else 180)
    def paintEvent(self, event):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        r = self.rect().adjusted(7,7,-7,-7)
        name, dark, accent, paper, motif = self.style_data
        p.fillRect(self.rect(), QColor("#e8edf2"))
        p.setBrush(QColor(paper)); p.setPen(QPen(QColor(accent), 5 if self.large else 3))
        p.drawRoundedRect(r, 7, 7)
        inner = r.adjusted(9,9,-9,-9)
        p.setPen(QPen(QColor(accent), 2)); p.drawRect(inner)
        header = inner.adjusted(5,5,-5,int(-inner.height()*0.70))
        p.fillRect(header, QColor(dark))
        p.setPen(QColor("#ffffff")); p.setFont(QFont("Tahoma", 9 if not self.large else 13, QFont.Bold))
        p.drawText(header, Qt.AlignCenter, "برنامه‌ریز ماهانه")
        p.setPen(QPen(QColor(accent), 2))
        if motif == "stars":
            for x,y in [(22,25),(65,42),(130,24),(185,55),(45,110),(160,120)]:
                p.drawLine(x,y-4,x,y+4); p.drawLine(x-4,y,x+4,y)
        elif motif in ("floral","leaves"):
            for x,y in [(22,25),(r.width()-25,35),(30,r.height()-30),(r.width()-35,r.height()-25)]:
                p.drawEllipse(x,y,10,6); p.drawEllipse(x+5,y-5,10,6)
        elif motif == "waves":
            for j in range(3):
                p.drawArc(inner.left()+j*3,inner.bottom()-30+j*6,inner.width()-j*6,30,0,180*16)
        elif motif == "geometric":
            p.drawPolygon(*[]) if False else None
            p.drawRect(inner.left()+8,inner.bottom()-28,22,18)
            p.drawEllipse(inner.right()-34,inner.bottom()-30,20,20)
        elif motif == "snow":
            for x,y in [(25,80),(inner.right()-25,90),(inner.center().x(),inner.bottom()-18)]:
                p.drawLine(x-5,y,x+5,y); p.drawLine(x,y-5,x,y+5)
        elif motif == "lines":
            for y in range(header.bottom()+15,inner.bottom()-8,15):
                p.drawLine(inner.left()+8,y,inner.right()-8,y)
        else:
            p.drawRoundedRect(inner.adjusted(12,header.height()+12,-12,-12),5,5)
        table = inner.adjusted(12, int(inner.height()*0.40), -12, -12)
        p.setPen(QPen(QColor(accent), 1)); p.drawRect(table)
        for j in range(1,4):
            x=table.left()+table.width()*j//4; p.drawLine(x,table.top(),x,table.bottom())
        for j in range(1,4):
            y=table.top()+table.height()*j//4; p.drawLine(table.left(),y,table.right(),y)
        p.end()

class MusicPlayer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.player = QMediaPlayer(self)
        root = QHBoxLayout(self); root.setContentsMargins(8,4,8,4)
        self.open_btn = QPushButton("انتخاب موسیقی")
        self.play_btn = QPushButton("▶ پخش")
        self.stop_btn = QPushButton("■ توقف")
        self.name = QLabel("فایلی انتخاب نشده")
        self.name.setMinimumWidth(140)
        self.position = QSlider(Qt.Horizontal); self.position.setRange(0,0)
        self.volume = QSlider(Qt.Horizontal); self.volume.setRange(0,100); self.volume.setValue(70); self.volume.setMaximumWidth(100)
        root.addWidget(QLabel("♫ پخش‌کننده")); root.addWidget(self.open_btn); root.addWidget(self.play_btn)
        root.addWidget(self.stop_btn); root.addWidget(self.name,1); root.addWidget(self.position,2)
        root.addWidget(QLabel("صدا")); root.addWidget(self.volume)
        self.open_btn.clicked.connect(self.open_file)
        self.play_btn.clicked.connect(self.toggle_play)
        self.stop_btn.clicked.connect(self.player.stop)
        self.volume.valueChanged.connect(self.player.setVolume)
        self.position.sliderMoved.connect(self.player.setPosition)
        self.player.durationChanged.connect(lambda d: self.position.setRange(0,d))
        self.player.positionChanged.connect(self.update_position)
        self.player.stateChanged.connect(self.update_button)
        self.setStyleSheet("MusicPlayer{background:#14283c;border:1px solid #d6b56d;border-radius:7px;} QLabel{color:#f7f5ef;} QPushButton{background:#d6b56d;color:#14283c;border:0;border-radius:5px;padding:6px 10px;}")
    def open_file(self):
        path,_=QFileDialog.getOpenFileName(self,"انتخاب فایل موسیقی","","Music (*.mp3 *.wav *.wma *.m4a *.aac *.ogg)")
        if path:
            self.player.setMedia(QMediaContent(QUrl.fromLocalFile(path)))
            self.name.setText(os.path.basename(path)); self.player.play()
    def toggle_play(self):
        if self.player.state()==QMediaPlayer.PlayingState:self.player.pause()
        else:self.player.play()
    def update_position(self,value):
        if not self.position.isSliderDown():self.position.setValue(value)
    def update_button(self,state):
        self.play_btn.setText("Ⅱ مکث" if state==QMediaPlayer.PlayingState else "▶ پخش")

def default_month():
    return {"mode":"weekly","title":"","quote":"","theme":"سرمه‌ای و طلایی","headers":[],"rows":[]}

def pdf_from_html(source, path, orientation=QPrinter.Landscape):
    printer = QPrinter(QPrinter.HighResolution)
    printer.setOutputFormat(QPrinter.PdfFormat)
    printer.setOutputFileName(path)
    printer.setPageSize(QPrinter.A4)
    printer.setOrientation(orientation)
    doc = QTextDocument()
    doc.setDefaultFont(QFont("Tahoma", 9))
    doc.setHtml(source)
    doc.print_(printer)

class MonthPage(QWidget):
    def __init__(self, month, data, parent=None):
        super().__init__(parent)
        self.month, self.data = month, data or default_month()
        self._build()
        self.load_data()
    def _build(self):
        root=QVBoxLayout(self)
        top=QHBoxLayout(); top.addWidget(QLabel("سربرگ ماه:"))
        self.title_edit=QLineEdit(); self.title_edit.setPlaceholderText("عنوان دلخواه برای این ماه"); top.addWidget(self.title_edit,2)
        top.addWidget(QLabel("تم:")); self.theme_combo=QComboBox(); self.theme_combo.addItems(list(THEMES)); top.addWidget(self.theme_combo,1)
        self.mode_combo=QComboBox(); self.mode_combo.addItem("برنامه هفتگی","weekly"); self.mode_combo.addItem("برنامه روزانه","daily"); top.addWidget(self.mode_combo,1); root.addLayout(top)
        qr=QHBoxLayout(); qr.addWidget(QLabel("جمله ماه:")); self.quote_edit=QLineEdit(); self.quote_edit.setPlaceholderText("جمله انگیزشی یا سخن بزرگان"); qr.addWidget(self.quote_edit,1); root.addLayout(qr)
        self.table=QTableWidget(); self.table.setAlternatingRowColors(True); self.table.setSelectionBehavior(QAbstractItemView.SelectItems); self.table.setLayoutDirection(Qt.RightToLeft); root.addWidget(self.table,1)
        controls=QHBoxLayout()
        for label,slot in [("افزودن سطر",self.add_row),("حذف سطر",self.remove_row),("افزودن ستون",self.add_column),("حذف ستون",self.remove_column)]:
            b=QPushButton(label); b.clicked.connect(slot); controls.addWidget(b)
        root.addLayout(controls)
        self.mode_combo.currentIndexChanged.connect(self.change_mode); self.theme_combo.currentTextChanged.connect(self.apply_theme)
        self.table.horizontalHeader().sectionDoubleClicked.connect(self.rename_column)
        self.table.verticalHeader().sectionDoubleClicked.connect(self.rename_row)
    def load_data(self):
        self.title_edit.setText(self.data.get("title","")); self.quote_edit.setText(self.data.get("quote",""))
        idx=self.theme_combo.findText(self.data.get("theme","سرمه‌ای و طلایی")); self.theme_combo.setCurrentIndex(max(0,idx))
        mode=self.data.get("mode","weekly"); self.mode_combo.setCurrentIndex(0 if mode=="weekly" else 1)
        headers=self.data.get("headers") or []; rows=self.data.get("rows") or []
        if headers and rows:
            self.table.setColumnCount(len(headers)); self.table.setRowCount(len(rows)); self.table.setHorizontalHeaderLabels(headers)
            for r,row in enumerate(rows):
                for c,value in enumerate(row[:len(headers)]): self.table.setItem(r,c,QTableWidgetItem(str(value)))
            rh=self.data.get("row_headers") or []
            for r in range(len(rows)):
                self.table.setVerticalHeaderItem(r,QTableWidgetItem(rh[r] if r<len(rh) else str(r+1)))
        else: self.set_default_table(mode)
        self.apply_theme(self.theme_combo.currentText())
    def set_default_table(self,mode):
        headers=["فعالیت","ساعت","توضیحات"] if mode=="daily" else ["روز / ساعت","۸ تا ۱۰","۱۰ تا ۱۲","۱۲ تا ۱۴","۱۴ تا ۱۶"]
        count=31 if mode=="daily" else 7
        self.table.clear(); self.table.setColumnCount(len(headers)); self.table.setRowCount(count); self.table.setHorizontalHeaderLabels(headers)
        days=["شنبه","یکشنبه","دوشنبه","سه‌شنبه","چهارشنبه","پنجشنبه","جمعه"]
        for i in range(count):
            self.table.setVerticalHeaderItem(i,QTableWidgetItem(days[i] if mode=="weekly" else "ردیف "+str(i+1)))
            if mode=="weekly": self.table.setItem(i,0,QTableWidgetItem(days[i]))
            else: self.table.setItem(i,0,QTableWidgetItem(str(i+1)))
        self.table.horizontalHeader().setStretchLastSection(True); self.table.resizeColumnsToContents()
    def change_mode(self): self.set_default_table(self.mode_combo.currentData())
    def rename_column(self,index):
        item=self.table.horizontalHeaderItem(index); old=item.text() if item else ""
        value,ok=QInputDialog.getText(self,"ویرایش عنوان ستون","عنوان جدید:",text=old)
        if ok: self.table.setHorizontalHeaderItem(index,QTableWidgetItem(value))
    def rename_row(self,index):
        item=self.table.verticalHeaderItem(index); old=item.text() if item else str(index+1)
        value,ok=QInputDialog.getText(self,"ویرایش عنوان ردیف","عنوان جدید:",text=old)
        if ok: self.table.setVerticalHeaderItem(index,QTableWidgetItem(value))
    def apply_theme(self,name):
        dark,accent,paper,panel,txt=THEMES.get(name,THEMES["سرمه‌ای و طلایی"])
        self.setStyleSheet("QWidget{background:%s;color:%s;} QLineEdit,QComboBox,QTableWidget{background:%s;color:#20252b;border:1px solid %s;padding:5px;} QHeaderView::section{background:%s;color:%s;padding:7px;border:1px solid %s;font-weight:bold;} QPushButton{background:%s;color:%s;border:1px solid %s;border-radius:6px;padding:7px 12px;} QPushButton:hover{background:%s;}"%(dark,txt,paper,accent,panel,txt,accent,panel,txt,accent,dark))
    def add_row(self):
        r=self.table.rowCount(); self.table.insertRow(r); self.table.setVerticalHeaderItem(r,QTableWidgetItem("ردیف "+str(r+1)))
    def remove_row(self):
        r=self.table.currentRow()
        if r>=0:self.table.removeRow(r)
    def add_column(self):
        c=self.table.columnCount(); self.table.insertColumn(c); self.table.setHorizontalHeaderItem(c,QTableWidgetItem("عنوان ستون"))
    def remove_column(self):
        c=self.table.currentColumn()
        if c>=0 and self.table.columnCount()>1:self.table.removeColumn(c)
    def get_data(self):
        headers=[(self.table.horizontalHeaderItem(c).text() if self.table.horizontalHeaderItem(c) else "") for c in range(self.table.columnCount())]
        rows=[]; row_headers=[]
        for r in range(self.table.rowCount()):
            rows.append([(self.table.item(r,c).text() if self.table.item(r,c) else "") for c in range(self.table.columnCount())])
            item=self.table.verticalHeaderItem(r); row_headers.append(item.text() if item else str(r+1))
        return {"mode":self.mode_combo.currentData(),"title":self.title_edit.text(),"quote":self.quote_edit.text(),
                "theme":self.theme_combo.currentText(),"headers":headers,"rows":rows,"row_headers":row_headers}
    def export_html(self, template_name="کلاسیک طلایی"):
        d=self.get_data()
        style=next((x for x in TEMPLATE_STYLES if x[0]==template_name),TEMPLATE_STYLES[0])
        name,dark,accent,paper,motif=style
        title=html.escape(d["title"] or self.month); quote=html.escape(d["quote"])
        headers="".join("<th dir='rtl'>%s</th>"%html.escape(x) for x in d["headers"])
        body="".join("<tr>"+"".join("<td dir='rtl'>%s</td>"%html.escape(x) for x in row)+"</tr>" for row in d["rows"])
        ornament = {
            "stars":"✦　✧　✦","floral":"❀　✿　❀","leaves":"❧　❦　❧","waves":"～～～～～～～～",
            "snow":"❄　❅　❄","pomegranate":"◆　❖　◆","geometric":"◇　◆　◇","lines":"━━━━━━━━━━━━",
            "paper":"❧　✦　❧","marble":"◇　◇　◇","minimal":"","classic":"✦　✧　✦"
        }.get(motif,"✦　✧　✦")
        return """<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><style>
        @page{size:A4 landscape;margin:10mm}
        html,body{direction:rtl;font-family:Tahoma;color:#222;background:%s;margin:0;padding:0}
        .frame{direction:rtl;border:9px double %s;padding:15px;min-height:175mm;background:%s;position:relative}
        .inner{border:1px solid %s;padding:14px;min-height:160mm}
        .ornament{text-align:center;color:%s;font-size:17pt;letter-spacing:5px;margin:2px 0 8px}
        h1{text-align:center;color:%s;font-size:21pt;border-bottom:3px double %s;padding:8px 0 13px;margin:0}
        .quote{text-align:center;color:%s;margin:12px 0 18px;font-size:10pt}
        table{border-collapse:collapse;width:100%%;direction:rtl;unicode-bidi:embed;table-layout:fixed;margin:0 auto}
        thead{display:table-header-group}
        th{background:%s;color:#fff;padding:9px;border:1px solid %s;text-align:center;direction:rtl}
        td{border:1px solid %s;padding:9px;height:25px;text-align:center;direction:rtl;unicode-bidi:plaintext}
        tr:nth-child(even){background:rgba(220,220,220,.25)}
        .foot{text-align:center;margin-top:15px;color:%s;font-size:9pt;border-top:1px solid %s;padding-top:9px}
        </style></head><body><div class="frame"><div class="inner"><div class="ornament">%s</div>
        <h1>%s</h1><div class="quote">%s</div>
        <table dir="rtl"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>
        <div class="foot">برنامه‌ریز ماهانه　|　%s</div></div></div></body></html>"""%(paper,accent,paper,accent,accent,dark,accent,dark,dark,accent,accent,dark,accent,ornament,title,quote,headers,body,html.escape(name))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("برنامه‌ریز ماهانه | Monthly Planner")
        icon_path=os.path.join(APP_DIR,"assets","monthlyplanner_icon.png")
        if os.path.exists(icon_path): self.setWindowIcon(QIcon(icon_path))
        self.resize(1250,820); self.setMinimumSize(900,600)
        self.pages=[]
        self.tabs=QTabWidget(); self.tabs.setLayoutDirection(Qt.RightToLeft)
        self.player=MusicPlayer()
        central=QWidget(); layout=QVBoxLayout(central)
        layout.setContentsMargins(6,6,6,6)
        layout.addWidget(self.tabs,1); layout.addWidget(self.player)
        self.setCentralWidget(central)
        self.selected_template="کلاسیک طلایی"
        saved=self.read_data()
        for month in MONTHS:
            page=MonthPage(month,saved.get(month,default_month()))
            self.pages.append(page); self.tabs.addTab(page,month)
        self.make_toolbar()
        self.statusBar().showMessage("اطلاعات هر ماه به‌صورت مستقل ذخیره می‌شود.")
        bg=os.path.join(APP_DIR,"assets","planner_background.svg").replace(os.sep,"/")
        self.setStyleSheet("QMainWindow{background-image:url('%s');background-position:center;background-repeat:no-repeat;background-color:#dce7ed;} QTabWidget{background:transparent;} QTabWidget::pane{border:2px solid #c5a46d;background:rgba(248,250,252,238);} QTabBar::tab{background:#203b54;color:white;padding:9px 13px;border:1px solid #d6b56d;} QTabBar::tab:selected{background:#d6b56d;color:#14283c;font-weight:bold;} QToolBar{background:#14283c;border:0;padding:5px;} QToolBar QPushButton{background:#d6b56d;color:#14283c;border:0;border-radius:5px;padding:7px 12px;}"%bg)

    def make_toolbar(self):
        bar=self.addToolBar("ابزارها"); bar.setMovable(False)
        actions=[("ذخیره برنامه",self.save_data),("PDF ماه",self.export_pdf),
                 ("PDF سال",self.export_all_pdf),("قالب خروجی",self.choose_template),
                 ("انتخاب فونت",self.choose_font),("رنگ دلخواه",self.custom_color)]
        for label,fn in actions:
            b=QPushButton(label); b.clicked.connect(fn); bar.addWidget(b)

    def read_data(self):
        try:
            if os.path.exists(DATA_FILE):
                with open(DATA_FILE,"r",encoding="utf-8") as f:
                    data=json.load(f)
                    return data if isinstance(data,dict) else {}
        except Exception:
            pass
        return {}

    def save_data(self):
        try:
            with open(DATA_FILE,"w",encoding="utf-8") as f:
                json.dump({p.month:p.get_data() for p in self.pages},f,ensure_ascii=False,indent=2)
            self.statusBar().showMessage("اطلاعات با موفقیت ذخیره شد.",4000)
        except Exception as e:
            QMessageBox.critical(self,"خطا","ذخیره اطلاعات انجام نشد:\\n"+str(e))

    def choose_template(self):
        dlg=TemplateGallery(self.selected_template,self)
        if dlg.exec_()==QDialog.Accepted:
            self.selected_template=dlg.selected
            self.statusBar().showMessage("قالب خروجی انتخاب شد: "+self.selected_template,4000)

    def export_page(self,page,path):
        pdf_from_html(page.export_html(self.selected_template),path,QPrinter.Landscape)

    def export_pdf(self):
        index=self.tabs.currentIndex()
        page=self.pages[index] if 0<=index<len(self.pages) else None
        if not page:return
        path,_=QFileDialog.getSaveFileName(self,"ذخیره PDF",page.month+".pdf","PDF (*.pdf)")
        if path:
            try:
                self.save_data(); self.export_page(page,path)
                QMessageBox.information(self,"انجام شد","فایل PDF ساخته شد.")
            except Exception as e:
                QMessageBox.critical(self,"خطا",str(e))

    def export_all_pdf(self):
        folder=QFileDialog.getExistingDirectory(self,"انتخاب پوشه خروجی")
        if not folder:return
        try:
            self.save_data()
            for page in self.pages:
                self.export_page(page,os.path.join(folder,page.month+".pdf"))
            QMessageBox.information(self,"انجام شد","PDF هر ۱۲ ماه ذخیره شد.")
        except Exception as e:
            QMessageBox.critical(self,"خطا",str(e))

    def choose_font(self):
        font,ok=QFontDialog.getFont(QApplication.font(),self,"انتخاب فونت")
        if ok: QApplication.setFont(font)

    def custom_color(self):
        color=QColorDialog.getColor(QColor("#d6b56d"),self,"انتخاب رنگ زمینه")
        if color.isValid(): self.setStyleSheet("QMainWindow{background:%s;}"%color.name())

    def closeEvent(self,event):
        self.save_data(); event.accept()


if __name__=="__main__":
    app=QApplication(sys.argv)
    app.setApplicationName("MonthlyPlanner")
    app.setLayoutDirection(Qt.RightToLeft)
    app.setFont(QFont("Tahoma",9))
    window=MainWindow(); window.show()
    sys.exit(app.exec_())
