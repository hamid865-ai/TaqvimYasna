# -*- coding: utf-8 -*-
import sys, os, sqlite3, calendar
from datetime import date, datetime, timedelta
from PyQt5.QtCore import Qt, QDate, QTime
from PyQt5.QtGui import QFont, QColor
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QStackedWidget, QFrame, QTableWidget, QTableWidgetItem,
    QHeaderView, QDialog, QLineEdit, QTextEdit, QComboBox, QDateEdit, QTimeEdit,
    QFormLayout, QMessageBox, QCheckBox, QSplitter)

APP_DIR = os.path.join(os.getenv("APPDATA") or os.path.expanduser("~"), "YasnaPlanner")
os.makedirs(APP_DIR, exist_ok=True)
DB = os.path.join(APP_DIR, "yasna.db")
NAVY, NAVY2, GOLD, BG, WHITE, MUTED = "#14283C", "#203B54", "#D6B56D", "#F4F1E9", "#FFFFFF", "#718096"

# Gregorian <-> Jalali conversion (Borkowski/Jalaali algorithm)
def g2j(gy, gm, gd):
    g_d_m = [0,31,59,90,120,151,181,212,243,273,304,334]
    if gy > 1600: jy=979; gy-=1600
    else: jy=0; gy-=621
    gy2=gy+1 if gm>2 else gy
    days=(365*gy)+(gy2+3)//4-(gy2+99)//100+(gy2+399)//400-80+gd+g_d_m[gm-1]
    jy += 33*(days//12053); days%=12053
    jy += 4*(days//1461); days%=1461
    if days>365: jy+=(days-1)//365; days=(days-1)%365
    jm=1+(days//31) if days<186 else 7+((days-186)//30)
    jd=1+(days%31) if days<186 else 1+((days-186)%30)
    return jy,jm,jd

def j2g(jy,jm,jd):
    jy += 1595
    days=-355668+(365*jy)+((jy//33)*8)+(((jy%33)+3)//4)+jd
    if jm<7: days+=(jm-1)*31
    else: days+=((jm-7)*30)+186
    gy=400*(days//146097); days%=146097
    if days>36524:
        gy+=100*((days-1)//36524); days=(days-1)%36524
        if days>=365: days+=1
    gy+=4*(days//1461); days%=1461
    if days>365:
        gy+=(days-1)//365; days=(days-1)%365
    gd=days+1
    leap=(gy%4==0 and gy%100!=0) or gy%400==0
    sal_a=[0,31,29 if leap else 28,31,30,31,30,31,31,30,31,30,31]
    gm=1
    while gm<=12 and gd>sal_a[gm]: gd-=sal_a[gm]; gm+=1
    return date(int(gy),int(gm),int(gd))

def fa_num(s):
    return str(s).translate(str.maketrans("0123456789","۰۱۲۳۴۵۶۷۸۹"))

class Store:
    def __init__(self):
        self.db=sqlite3.connect(DB); self.db.row_factory=sqlite3.Row
        self.db.execute("""CREATE TABLE IF NOT EXISTS tasks(
            id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT NOT NULL,description TEXT DEFAULT '',
            due TEXT NOT NULL,priority TEXT DEFAULT 'متوسط',category TEXT DEFAULT 'شخصی',
            done INTEGER DEFAULT 0,created TEXT NOT NULL)""")
        self.db.execute("""CREATE TABLE IF NOT EXISTS notes(
            id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT NOT NULL,body TEXT DEFAULT '',created TEXT NOT NULL)""")
        self.db.commit()
    def tasks(self):
        return self.db.execute("SELECT * FROM tasks ORDER BY done, due").fetchall()
    def add_task(self, title, desc, due, priority, category):
        self.db.execute("INSERT INTO tasks(title,description,due,priority,category,created) VALUES(?,?,?,?,?,?)",
            (title,desc,due,priority,category,datetime.now().isoformat(timespec="seconds"))); self.db.commit()
    def set_done(self, task_id, done):
        self.db.execute("UPDATE tasks SET done=? WHERE id=?",(int(done),task_id)); self.db.commit()
    def delete_task(self, task_id):
        self.db.execute("DELETE FROM tasks WHERE id=?",(task_id,)); self.db.commit()
    def notes(self):
        return self.db.execute("SELECT * FROM notes ORDER BY id DESC").fetchall()
    def add_note(self,title,body):
        self.db.execute("INSERT INTO notes(title,body,created) VALUES(?,?,?)",(title,body,datetime.now().isoformat(timespec="seconds"))); self.db.commit()
    def delete_note(self,nid):
        self.db.execute("DELETE FROM notes WHERE id=?",(nid,)); self.db.commit()

class TaskDialog(QDialog):
    def __init__(self,parent=None):
        super().__init__(parent); self.setWindowTitle("برنامه جدید"); self.setMinimumWidth(420)
        form=QFormLayout(self)
        self.title=QLineEdit(); self.title.setPlaceholderText("مثلاً مطالعه کتاب")
        self.desc=QTextEdit(); self.desc.setMaximumHeight(75)
        self.date=QLineEdit(); jy,jm,jd=g2j(date.today().year,date.today().month,date.today().day)
        self.date.setText("%04d/%02d/%02d"%(jy,jm,jd)); self.date.setPlaceholderText("۱۴۰۵/۰۱/۰۱")
        self.time=QTimeEdit(); self.time.setDisplayFormat("HH:mm"); self.time.setTime(QTime.currentTime())
        self.priority=QComboBox(); self.priority.addItems(["کم","متوسط","زیاد","فوری"])
        self.category=QComboBox(); self.category.addItems(["شخصی","کاری","خانواده","سلامتی","مطالعه","مالی","متفرقه"])
        form.addRow("عنوان:",self.title); form.addRow("توضیحات:",self.desc); form.addRow("تاریخ شمسی:",self.date)
        form.addRow("ساعت:",self.time); form.addRow("اولویت:",self.priority); form.addRow("دسته‌بندی:",self.category)
        buttons=QHBoxLayout(); ok=QPushButton("ذخیره برنامه"); cancel=QPushButton("انصراف")
        ok.clicked.connect(self.accept); cancel.clicked.connect(self.reject); buttons.addWidget(ok); buttons.addWidget(cancel); form.addRow(buttons)
    def values(self):
        try:
            p=[int(x) for x in self.date.text().strip().replace("-","/").split("/")]
            if len(p)!=3: raise ValueError()
            d=j2g(*p); t=self.time.time()
            due=datetime(d.year,d.month,d.day,t.hour(),t.minute()).isoformat(timespec="minutes")
            return self.title.text().strip(),self.desc.toPlainText().strip(),due,self.priority.currentText(),self.category.currentText()
        except Exception: raise ValueError("تاریخ شمسی را به شکل ۱۴۰۵/۰۱/۰۱ وارد کنید.")

class Main(QMainWindow):
    def __init__(self):
        super().__init__(); self.store=Store(); self.setWindowTitle("پلنر یسنا | Yasna Planner")
        self.resize(1180,760); self.setMinimumSize(900,620)
        central=QWidget(); self.setCentralWidget(central); outer=QHBoxLayout(central); outer.setContentsMargins(0,0,0,0); outer.setSpacing(0)
        side=QFrame(); side.setFixedWidth(205); side.setStyleSheet("background:%s;"%NAVY)
        sv=QVBoxLayout(side); brand=QLabel("✦ یسنا"); brand.setStyleSheet("color:%s;font-size:26px;font-weight:bold;padding:22px;"%GOLD); sv.addWidget(brand)
        self.stack=QStackedWidget()
        self.pages=[self.dashboard_page(),self.tasks_page(),self.calendar_page(),self.notes_page()]
        labels=["داشبورد","برنامه‌ها","تقویم","یادداشت‌ها"]
        for i,name in enumerate(labels):
            b=QPushButton(name); b.setCursor(Qt.PointingHandCursor); b.setStyleSheet("QPushButton{text-align:right;color:white;background:transparent;padding:14px;border:0;font-size:15px;} QPushButton:hover{background:%s;color:%s;}"%(NAVY2,GOLD))
            b.clicked.connect(lambda checked=False,idx=i:self.navigate(idx)); sv.addWidget(b)
        sv.addStretch(); foot=QLabel("برنامه‌ریزی با آرامش"); foot.setStyleSheet("color:#AAB7C4;padding:15px;"); sv.addWidget(foot)
        outer.addWidget(side); outer.addWidget(self.stack,1)
        for p in self.pages:self.stack.addWidget(p)
        self.refresh_all()
    def page(self,title):
        w=QWidget(); v=QVBoxLayout(w); v.setContentsMargins(28,24,28,24); h=QLabel(title); h.setStyleSheet("font-size:24px;font-weight:bold;color:%s;"%NAVY); v.addWidget(h); return w,v
    def dashboard_page(self):
        w,v=self.page("داشبورد"); self.dash_summary=QLabel(); self.dash_summary.setStyleSheet("font-size:17px;color:%s;background:white;padding:22px;border-radius:12px;"%NAVY); v.addWidget(self.dash_summary)
        self.dash_list=QTableWidget(0,4); self.dash_list.setHorizontalHeaderLabels(["برنامه","تاریخ","اولویت","وضعیت"]); self.dash_list.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); v.addWidget(self.dash_list)
        add=QPushButton("＋ افزودن برنامه"); add.clicked.connect(self.add_task); v.addWidget(add); return w
    def tasks_page(self):
        w,v=self.page("مدیریت برنامه‌ها"); bar=QHBoxLayout(); add=QPushButton("＋ برنامه جدید"); add.clicked.connect(self.add_task); refresh=QPushButton("به‌روزرسانی"); refresh.clicked.connect(self.refresh_all); bar.addWidget(add);bar.addWidget(refresh);bar.addStretch();v.addLayout(bar)
        self.task_table=QTableWidget(0,7); self.task_table.setHorizontalHeaderLabels(["انجام شد","عنوان","تاریخ و ساعت","اولویت","دسته‌بندی","توضیحات","شناسه"]); self.task_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); self.task_table.setColumnHidden(6,True); self.task_table.setAlternatingRowColors(True);v.addWidget(self.task_table)
        actions=QHBoxLayout(); done=QPushButton("تغییر وضعیت انجام"); done.clicked.connect(self.toggle_selected); delete=QPushButton("حذف برنامه"); delete.clicked.connect(self.delete_selected); actions.addWidget(done);actions.addWidget(delete);actions.addStretch();v.addLayout(actions);return w
    def calendar_page(self):
        w,v=self.page("تقویم برنامه‌ها"); self.month_label=QLabel();self.month_label.setStyleSheet("font-size:18px;color:%s;"%NAVY);v.addWidget(self.month_label)
        self.calendar_table=QTableWidget(6,7);self.calendar_table.setHorizontalHeaderLabels(["شنبه","یکشنبه","دوشنبه","سه‌شنبه","چهارشنبه","پنجشنبه","جمعه"]);self.calendar_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch);self.calendar_table.verticalHeader().setDefaultSectionSize(75);v.addWidget(self.calendar_table)
        self.calendar_hint=QLabel("برنامه‌های ثبت‌شده در روزهای مربوط نمایش داده می‌شوند.");v.addWidget(self.calendar_hint);return w
    def notes_page(self):
        w,v=self.page("یادداشت‌های روزانه"); row=QHBoxLayout(); self.note_title=QLineEdit();self.note_title.setPlaceholderText("عنوان یادداشت");self.note_body=QTextEdit();self.note_body.setPlaceholderText("متن یادداشت...")
        save=QPushButton("ذخیره یادداشت");save.clicked.connect(self.add_note);row.addWidget(self.note_title,1);row.addWidget(save);v.addLayout(row);v.addWidget(self.note_body)
        self.notes_list=QTableWidget(0,3);self.notes_list.setHorizontalHeaderLabels(["عنوان","متن","شناسه"]);self.notes_list.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch);self.notes_list.setColumnHidden(2,True);v.addWidget(self.notes_list)
        delete=QPushButton("حذف یادداشت انتخاب‌شده");delete.clicked.connect(self.delete_note);v.addWidget(delete);return w
    def navigate(self,i): self.stack.setCurrentIndex(i);self.refresh_all()
    def add_task(self):
        d=TaskDialog(self)
        if d.exec_()==QDialog.Accepted:
            try:
                vals=d.values()
                if not vals[0]: raise ValueError("عنوان برنامه را وارد کنید.")
                self.store.add_task(*vals);self.refresh_all()
            except Exception as e: QMessageBox.warning(self,"ورودی نامعتبر",str(e))
    def refresh_all(self):
        rows=self.store.tasks(); today=date.today().isoformat(); done=sum(r["done"] for r in rows); pending=len(rows)-done
        overdue=sum((not r["done"] and r["due"][:10]<today) for r in rows)
        if hasattr(self,"dash_summary"):
            ty,tm,td=g2j(date.today().year,date.today().month,date.today().day)
            self.dash_summary.setText("امروز: %04d/%02d/%02d    |    کل برنامه‌ها: %s    |    انجام‌شده: %s    |    باقی‌مانده: %s    |    عقب‌افتاده: %s"%(ty,tm,td,len(rows),done,pending,overdue))
        for table in [getattr(self,"task_table",None),getattr(self,"dash_list",None)]:
            if table is None:continue
            chosen=rows if table is self.task_table else [r for r in rows if not r["done"]][:8]
            table.setRowCount(len(chosen))
            for i,r in enumerate(chosen):
                dt=datetime.fromisoformat(r["due"]); jy,jm,jd=g2j(dt.year,dt.month,dt.day); when="%04d/%02d/%02d %02d:%02d"%(jy,jm,jd,dt.hour,dt.minute)
                if table is self.dash_list:
                    vals=[r["title"],when,r["priority"],("انجام‌شده" if r["done"] else "در انتظار")]
                else:
                    vals=[("✓" if r["done"] else "○"),r["title"],when,r["priority"],r["category"],r["description"],str(r["id"])]
                for c,val in enumerate(vals):
                    item=QTableWidgetItem(str(val));item.setTextAlignment(Qt.AlignCenter)
                    if r["done"]: item.setForeground(Qt.gray)
                    elif r["due"][:10]<today:item.setForeground(Qt.red)
                    table.setItem(i,c,item)
        self.refresh_calendar();self.refresh_notes()
    def refresh_calendar(self):
        if not hasattr(self,"calendar_table"):return
        now=date.today(); jy,jm,jd=g2j(now.year,now.month,now.day)
        self.month_label.setText("تقویم شمسی: %04d/%02d"%(jy,jm))
        first=j2g(jy,jm,1)
        if jm<12: next_first=j2g(jy,jm+1,1)
        else: next_first=j2g(jy+1,1,1)
        days=(next_first-first).days
        offset=(first.weekday()+2)%7
        self.calendar_table.clearContents()
        byday={}
        for r in self.store.tasks():
            dt=datetime.fromisoformat(r["due"]); ty,tm,td=g2j(dt.year,dt.month,dt.day)
            if ty==jy and tm==jm: byday.setdefault(td,[]).append(r["title"])
        for day in range(1,days+1):
            pos=offset+day-1; row=pos//7; col=pos%7
            names=byday.get(day,[])
            cell=QTableWidgetItem(fa_num(str(day))+("\n"+"، ".join(names[:2]) if names else ""))
            cell.setTextAlignment(Qt.AlignCenter)
            if day==jd:cell.setBackground(QColor("#F3E6C7"))
            if names:cell.setToolTip("\n".join(names))
            self.calendar_table.setItem(row,col,cell)
    def toggle_selected(self):
        row=self.task_table.currentRow()
        if row<0:return
        tid=int(self.task_table.item(row,6).text()); rec=next((x for x in self.store.tasks() if x["id"]==tid),None)
        if rec:self.store.set_done(tid,not rec["done"]);self.refresh_all()
    def delete_selected(self):
        row=self.task_table.currentRow()
        if row<0:return
        tid=int(self.task_table.item(row,6).text())
        if QMessageBox.question(self,"حذف","این برنامه حذف شود؟")==QMessageBox.Yes:self.store.delete_task(tid);self.refresh_all()
    def add_note(self):
        title=self.note_title.text().strip();body=self.note_body.toPlainText().strip()
        if not title:return QMessageBox.warning(self,"یادداشت","عنوان یادداشت را وارد کنید.")
        self.store.add_note(title,body);self.note_title.clear();self.note_body.clear();self.refresh_notes()
    def refresh_notes(self):
        if not hasattr(self,"notes_list"):return
        rows=self.store.notes();self.notes_list.setRowCount(len(rows))
        for i,r in enumerate(rows):
            for c,val in enumerate([r["title"],r["body"],str(r["id"])]):self.notes_list.setItem(i,c,QTableWidgetItem(str(val)))
    def delete_note(self):
        row=self.notes_list.currentRow()
        if row<0:return
        self.store.delete_note(int(self.notes_list.item(row,2).text()));self.refresh_notes()

def main():
    app=QApplication(sys.argv);app.setLayoutDirection(Qt.RightToLeft);app.setFont(QFont("Tahoma",10))
    app.setStyleSheet("QMainWindow,QWidget{background:%s;color:%s;} QPushButton{background:%s;color:white;border:0;border-radius:7px;padding:10px 16px;} QPushButton:hover{background:%s;} QLineEdit,QTextEdit,QComboBox,QDateEdit,QTimeEdit,QTableWidget{background:white;border:1px solid #D9D3C7;border-radius:5px;padding:5px;} QHeaderView::section{background:%s;color:white;padding:8px;border:0;} QTableWidget{gridline-color:#E7E1D6;}"%(BG,NAVY,NAVY2,NAVY,GOLD))
    win=Main();win.show();sys.exit(app.exec_())
if __name__=="__main__":main()
