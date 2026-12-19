# -*- coding: utf-8 -*-
import sys, os, json, html, re
from html.parser import HTMLParser
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor, QTextCharFormat, QTextCursor, QTextDocument, QIcon
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
    QTableWidget, QTableWidgetItem, QPushButton, QLabel, QLineEdit, QTextEdit,
    QComboBox, QFileDialog, QMessageBox, QColorDialog, QInputDialog, QAbstractItemView,
    QFontDialog, QToolBar, QAction, QFontComboBox, QSpinBox, QSplitter
)
from PyQt5.QtPrintSupport import QPrinter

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
    def export_html(self):
        d=self.get_data(); dark,accent,paper,panel,txt=THEMES.get(d["theme"],THEMES["سرمه‌ای و طلایی"])
        title=html.escape(d["title"] or self.month); quote=html.escape(d["quote"])
        headers="".join("<th>%s</th>"%html.escape(x) for x in d["headers"])
        body="".join("<tr>"+"".join("<td>%s</td>"%html.escape(x) for x in row)+"</tr>" for row in d["rows"])
        return """<!doctype html><html><head><meta charset="utf-8"><style>@page{size:A4 landscape;margin:14mm}body{direction:rtl;font-family:Tahoma;color:#222;background:%s}.frame{border:6px double %s;padding:16px;min-height:170mm;background:%s}h1{text-align:center;color:%s;font-size:22pt;border-bottom:2px solid %s;padding-bottom:12px}.quote{text-align:center;color:%s;margin:10px 0 18px}table{border-collapse:collapse;width:100%%;direction:rtl}th{background:%s;color:%s;padding:9px;border:1px solid %s}td{border:1px solid %s;padding:9px;height:25px;text-align:center}tr:nth-child(even){background:#f0f0f0}.foot{text-align:center;margin-top:18px;color:%s;font-size:9pt;border-top:1px solid %s;padding-top:10px}</style></head><body><div class="frame"><h1>✦ %s ✦</h1><div class="quote">%s</div><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table><div class="foot">برنامه‌ریز ماهانه</div></div></body></html>"""%(paper,accent,paper,dark,accent,dark,panel,txt,accent,accent,dark,accent,title,quote,headers,body)

class HtmlToDocx(HTMLParser):
    def __init__(self,doc):
        HTMLParser.__init__(self); self.doc=doc; self.p=None; self.bold=False; self.italic=False; self.underline=False; self.list_mode=None
    def handle_starttag(self,tag,attrs):
        if tag in ("p","h1","h2","h3","li"):
            self.p=self.doc.add_paragraph()
            if tag.startswith("h"): self.p.style="Heading "+tag[1]
            if tag=="li": self.p.style="List Bullet" if self.list_mode!="ol" else "List Number"
        elif tag=="br" and self.p:self.p.add_run().add_break()
        elif tag=="b" or tag=="strong": self.bold=True
        elif tag=="i" or tag=="em": self.italic=True
        elif tag=="u": self.underline=True
        elif tag=="ul": self.list_mode="ul"
        elif tag=="ol": self.list_mode="ol"
    def handle_endtag(self,tag):
        if tag in ("p","h1","h2","h3","li"): self.p=None
        elif tag in ("b","strong"): self.bold=False
        elif tag in ("i","em"): self.italic=False
        elif tag=="u": self.underline=False
        elif tag in ("ul","ol"): self.list_mode=None
    def handle_data(self,data):
        if not data.strip() and self.p is None:return
        if self.p is None:self.p=self.doc.add_paragraph()
        run=self.p.add_run(data); run.bold=self.bold; run.italic=self.italic; run.underline=self.underline

def docx_to_html(path):
    from docx import Document
    d=Document(path); out=[]
    for p in d.paragraphs:
        tag="h1" if p.style and p.style.name.startswith("Heading 1") else "p"
        bits=[]
        for r in p.runs:
            s=html.escape(r.text).replace("\n","<br>")
            if r.bold:s="<b>"+s+"</b>"
            if r.italic:s="<i>"+s+"</i>"
            if r.underline:s="<u>"+s+"</u>"
            bits.append(s)
        out.append("<%s>%s</%s>"%(tag,"".join(bits),tag))
    for table in d.tables:
        out.append("<table border='1' cellspacing='0' cellpadding='5'>")
        for row in table.rows:
            out.append("<tr>"+"".join("<td>"+html.escape(cell.text)+"</td>" for cell in row.cells)+"</tr>")
        out.append("</table>")
    return "<html><body dir='rtl'>%s</body></html>"%"".join(out)

def html_to_docx(source,path):
    from docx import Document
    from docx.shared import Cm, Pt
    d=Document(); sec=d.sections[0]; sec.top_margin=Cm(2); sec.bottom_margin=Cm(2); sec.left_margin=Cm(2); sec.right_margin=Cm(2)
    parser=HtmlToDocx(d); parser.feed(source)
    for p in d.paragraphs:
        p.alignment=2
        for r in p.runs:r.font.name="Tahoma"; r.font.size=Pt(11)
    d.save(path)

class DocumentTab(QWidget):
    def __init__(self,title="سند جدید",path=None,parent=None):
        super().__init__(parent); self.path=path; self.title=title
        layout=QVBoxLayout(self); self.editor=QTextEdit(); self.editor.setAcceptRichText(True); self.editor.setLayoutDirection(Qt.RightToLeft)
        self.editor.setPlaceholderText("متن سند خود را اینجا بنویسید یا یک فایل Word باز کنید...")
        layout.addWidget(self.editor)

class WordEditorPage(QWidget):
    def __init__(self,parent=None):
        super().__init__(parent); self.docs=QTabWidget(); self.docs.setTabsClosable(True); self.docs.tabCloseRequested.connect(self.close_doc)
        self._build(); self.new_document()
    def _build(self):
        root=QVBoxLayout(self)
        actions=QHBoxLayout()
        for label,fn in [("سند جدید",self.new_document),("بازکردن Word",self.open_word),("بازکردن متن",self.open_text),("ذخیره Word",self.save_word),("خروجی PDF",self.export_pdf)]:
            b=QPushButton(label); b.clicked.connect(fn); actions.addWidget(b)
        root.addLayout(actions)
        fmt=QHBoxLayout()
        self.fonts=QFontComboBox(); self.fonts.currentFontChanged.connect(self.set_font); fmt.addWidget(self.fonts)
        self.size=QSpinBox(); self.size.setRange(6,72); self.size.setValue(12); self.size.valueChanged.connect(self.set_size); fmt.addWidget(self.size)
        for label,fn in [("B",self.toggle_bold),("I",self.toggle_italic),("U",self.toggle_underline),("راست‌چین",lambda:self.align(Qt.AlignRight)),("وسط‌چین",lambda:self.align(Qt.AlignHCenter)),("چپ‌چین",lambda:self.align(Qt.AlignLeft)),("رنگ متن",self.text_color)]:
            b=QPushButton(label); b.clicked.connect(fn); fmt.addWidget(b)
        root.addLayout(fmt); root.addWidget(self.docs,1)
        note=QLabel("ویرایش متن، قلم، اندازه، ضخیم/مورب/زیرخط، رنگ و چینش؛ ذخیره در قالب DOCX و خروجی PDF.")
        note.setStyleSheet("color:#64748b;padding:4px"); root.addWidget(note)
    def current(self): return self.docs.currentWidget()
    def new_document(self):
        doc=DocumentTab(); i=self.docs.addTab(doc,doc.title); self.docs.setCurrentIndex(i)
    def close_doc(self,index):
        if self.docs.count()>1:self.docs.removeTab(index)
        else:
            w=self.docs.widget(index); w.editor.clear(); w.path=None; w.title="سند جدید"; self.docs.setTabText(index,w.title)
    def open_word(self):
        path,_=QFileDialog.getOpenFileName(self,"بازکردن فایل Word","","Word (*.docx)")
        if not path:return
        try:
            doc=DocumentTab(os.path.basename(path),path); doc.editor.setHtml(docx_to_html(path))
            i=self.docs.addTab(doc,doc.title); self.docs.setCurrentIndex(i)
        except Exception as e: QMessageBox.critical(self,"خطا در بازکردن Word",str(e))
    def open_text(self):
        path,_=QFileDialog.getOpenFileName(self,"بازکردن فایل متنی","","Text/HTML (*.txt *.html *.htm)")
        if not path:return
        try:
            doc=DocumentTab(os.path.basename(path),path)
            with open(path,"r",encoding="utf-8-sig") as f: content=f.read()
            if path.lower().endswith((".html",".htm")):doc.editor.setHtml(content)
            else:doc.editor.setPlainText(content)
            i=self.docs.addTab(doc,doc.title); self.docs.setCurrentIndex(i)
        except Exception as e: QMessageBox.critical(self,"خطا",str(e))
    def save_word(self):
        w=self.current()
        if not w:return
        path=w.path
        if not path or not path.lower().endswith(".docx"):
            path,_=QFileDialog.getSaveFileName(self,"ذخیره فایل Word","سند جدید.docx","Word (*.docx)")
        if not path:return
        if not path.lower().endswith(".docx"):path+=".docx"
        try:
            html_to_docx(w.editor.toHtml(),path); w.path=path; w.title=os.path.basename(path); self.docs.setTabText(self.docs.currentIndex(),w.title)
            QMessageBox.information(self,"ذخیره شد","فایل Word ذخیره شد.")
        except Exception as e: QMessageBox.critical(self,"خطا در ذخیره Word",str(e))
    def export_pdf(self):
        w=self.current()
        if not w:return
        path,_=QFileDialog.getSaveFileName(self,"خروجی PDF","سند.pdf","PDF (*.pdf)")
        if not path:return
        if not path.lower().endswith(".pdf"):path+=".pdf"
        try:pdf_from_html(w.editor.toHtml(),path,QPrinter.Portrait); QMessageBox.information(self,"انجام شد","فایل PDF ساخته شد.")
        except Exception as e:QMessageBox.critical(self,"خطا در PDF",str(e))
    def merge_format(self,fmt):
        w=self.current()
        if not w:return
        cursor=w.editor.textCursor()
        if not cursor.hasSelection():cursor.select(QTextCursor.WordUnderCursor)
        cursor.mergeCharFormat(fmt); w.editor.mergeCurrentCharFormat(fmt)
    def toggle_bold(self):
        f=QTextCharFormat(); f.setFontWeight(QFont.Normal if self.current().editor.fontWeight()==QFont.Bold else QFont.Bold); self.merge_format(f)
    def toggle_italic(self):
        f=QTextCharFormat(); f.setFontItalic(not self.current().editor.fontItalic()); self.merge_format(f)
    def toggle_underline(self):
        f=QTextCharFormat(); f.setFontUnderline(not self.current().editor.fontUnderline()); self.merge_format(f)
    def set_font(self,font):
        f=QTextCharFormat(); f.setFontFamily(font.family()); self.merge_format(f)
    def set_size(self,size):
        f=QTextCharFormat(); f.setFontPointSize(size); self.merge_format(f)
    def align(self,value):
        if self.current():self.current().editor.setAlignment(value)
    def text_color(self):
        color=QColorDialog.getColor(Qt.black,self,"رنگ متن")
        if color.isValid():
            f=QTextCharFormat(); f.setForeground(color); self.merge_format(f)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__(); self.setWindowTitle("برنامه‌ریز ماهانه | Monthly Planner"); self.setWindowIcon(QIcon(os.path.join(APP_DIR,"assets","monthlyplanner_icon.png"))); self.resize(1250,820); self.setMinimumSize(900,600)
        self.pages=[]; self.tabs=QTabWidget(); self.tabs.setLayoutDirection(Qt.RightToLeft); self.setCentralWidget(self.tabs)
        saved=self.read_data()
        for month in MONTHS:
            page=MonthPage(month,saved.get(month,default_month())); self.pages.append(page); self.tabs.addTab(page,month)
        self.word_page=WordEditorPage(); self.tabs.addTab(self.word_page,"ویرایشگر Word")
        self.make_toolbar(); self.statusBar().showMessage("اطلاعات هر ماه به‌صورت مستقل ذخیره می‌شود.")
        bg=os.path.join(APP_DIR,"assets","planner_background.svg").replace(os.sep,"/")
        self.setStyleSheet("QMainWindow{background-image:url(\'%s\');background-position:center;background-repeat:no-repeat;background-color:#dce7ed;} QTabWidget{background:transparent;} QTabWidget::pane{border:2px solid #c5a46d;background:rgba(248,250,252,238);} QTabBar::tab{background:#203b54;color:white;padding:9px 13px;border:1px solid #d6b56d;} QTabBar::tab:selected{background:#d6b56d;color:#14283c;font-weight:bold;} QToolBar{background:#14283c;border:0;padding:5px;} QToolBar QPushButton{background:#d6b56d;color:#14283c;border:0;border-radius:5px;padding:7px 12px;}"%bg)
    def make_toolbar(self):
        bar=self.addToolBar("ابزارها"); bar.setMovable(False)
        for label,fn in [("ذخیره برنامه",self.save_data),("PDF ماه",self.export_pdf),("PDF سال",self.export_all_pdf),("انتخاب فونت",self.choose_font),("رنگ دلخواه",self.custom_color)]:
            b=QPushButton(label); b.clicked.connect(fn); bar.addWidget(b)
    def read_data(self):
        try:
            if os.path.exists(DATA_FILE):
                with open(DATA_FILE,"r",encoding="utf-8") as f:
                    data=json.load(f); return data if isinstance(data,dict) else {}
        except Exception:pass
        return {}
    def save_data(self):
        try:
            with open(DATA_FILE,"w",encoding="utf-8") as f:json.dump({p.month:p.get_data() for p in self.pages},f,ensure_ascii=False,indent=2)
            self.statusBar().showMessage("اطلاعات با موفقیت ذخیره شد.",4000)
        except Exception as e:QMessageBox.critical(self,"خطا","ذخیره اطلاعات انجام نشد:\n"+str(e))
    def export_page(self,page,path):pdf_from_html(page.export_html(),path,QPrinter.Landscape)
    def export_pdf(self):
        page=self.pages[self.tabs.currentIndex()] if self.tabs.currentIndex()<len(self.pages) else None
        if not page:return
        path,_=QFileDialog.getSaveFileName(self,"ذخیره PDF",page.month+".pdf","PDF (*.pdf)")
        if path:
            try:self.save_data(); self.export_page(page,path); QMessageBox.information(self,"انجام شد","فایل PDF ساخته شد.")
            except Exception as e:QMessageBox.critical(self,"خطا",str(e))
    def export_all_pdf(self):
        folder=QFileDialog.getExistingDirectory(self,"انتخاب پوشه خروجی")
        if not folder:return
        try:
            self.save_data()
            for page in self.pages:self.export_page(page,os.path.join(folder,page.month+".pdf"))
            QMessageBox.information(self,"انجام شد","PDF هر ۱۲ ماه ذخیره شد.")
        except Exception as e:QMessageBox.critical(self,"خطا",str(e))
    def choose_font(self):
        font,ok=QFontDialog.getFont(QApplication.font(),self,"انتخاب فونت")
        if ok:QApplication.setFont(font)
    def custom_color(self):
        color=QColorDialog.getColor(QColor("#d6b56d"),self,"انتخاب رنگ زمینه")
        if color.isValid():self.setStyleSheet("QMainWindow{background:%s;}"%color.name())
    def closeEvent(self,event):self.save_data(); event.accept()

if __name__=="__main__":
    app=QApplication(sys.argv); app.setApplicationName("MonthlyPlanner"); app.setLayoutDirection(Qt.RightToLeft); app.setFont(QFont("Tahoma",9))
    window=MainWindow(); window.show(); sys.exit(app.exec_())
