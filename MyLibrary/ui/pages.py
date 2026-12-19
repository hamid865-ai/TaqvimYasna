
# -*- coding: utf-8 -*-
"""Operational pages for HomeLib. Python 3.8 / PyQt5 compatible."""
import csv
import shutil
import uuid
from pathlib import Path
from datetime import datetime
from PyQt5.QtCore import Qt, QTimer, QDate, QTime
from ui.jalali_calendar import JalaliDateEdit
from ui.search_widgets import attach_persian_prefix_search, normalize_search_text

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QDialog,
    QFormLayout, QComboBox, QTextEdit, QCheckBox, QSpinBox, QDoubleSpinBox,
    QTabWidget, QFileDialog, QInputDialog, QDateEdit, QTimeEdit, QCompleter
)


def val(v):
    return "" if v is None else str(v)


class EditDialog(QDialog):
    def __init__(self, db, title, specs, record=None, parent=None):
        super().__init__(parent)
        self.db, self.specs = db, specs
        self.record = record or {}
        self.controls = {}
        self.setWindowTitle(title)
        self.setMinimumWidth(520)
        self.setLayoutDirection(Qt.RightToLeft)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(14, 12, 14, 12)
        outer.setSpacing(8)
        form = QFormLayout()
        form.setContentsMargins(2, 2, 2, 2)
        form.setHorizontalSpacing(12)
        form.setVerticalSpacing(5)
        form.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)
        for spec in specs:
            key, label, kind = spec[:3]
            w = self.make_control(spec)
            self.controls[key] = w
            form.addRow(label + (" *" if len(spec)>3 and spec[3] else ""), w)
        outer.addLayout(form)
        row = QHBoxLayout()
        ok, cancel = QPushButton("ذخیره"), QPushButton("انصراف")
        ok.clicked.connect(self.accept)
        cancel.clicked.connect(self.reject)
        row.addWidget(ok); row.addWidget(cancel)
        outer.addLayout(row)
        self.adjustSize()
        self.setMaximumHeight(self.sizeHint().height() + 8)

    def _compact_control(self, widget, height=38):
        widget.setMinimumHeight(height)
        widget.setMaximumHeight(height)
        return widget

    def make_control(self, s):
        key, label, kind = s[:3]
        v = self.record.get(key)
        if kind == "choice":
            w = QComboBox()
            for label, stored in s[4]:
                w.addItem(label, stored)
            idx = w.findData(v)
            if idx >= 0: w.setCurrentIndex(idx)
            return self._compact_control(w)
        if kind in ("fk", "fk_search"):
            w = QComboBox()
            w.setEditable(True)
            w.setInsertPolicy(QComboBox.NoInsert)
            w.setMaxVisibleItems(14)
            w.addItem("— جستجو و انتخاب —", None)
            with self.db.session() as c:
                sql = 'SELECT "%s","%s" FROM "%s"' % (s[5], s[6], s[4])
                params = ()
                if s[4] == "Persons":
                    sql += ' WHERE IsActive=1'
                    if v is not None:
                        sql += ' OR "%s"=?' % s[5]
                        params = (v,)
                rows = c.execute(sql + ' ORDER BY "%s"' % s[6], params).fetchall()
            for r in rows:
                w.addItem(val(r[1]), r[0])
            idx = w.findData(v)
            w.setCurrentIndex(idx if idx >= 0 else 0)
            attach_persian_prefix_search(w)
            return self._compact_control(w, 38)
        if kind == "date":
            w = JalaliDateEdit()
            w.setMinimumDate(QDate(1900, 1, 1))
            if v:
                parsed = QDate.fromString(val(v), "yyyy-MM-dd")
                w.setDate(parsed if parsed.isValid() else QDate.currentDate())
            else:
                # New date fields default to today in the Jalali display.
                w.setDate(QDate.currentDate())
            return self._compact_control(w, 38)
        if kind == "datetime":
            w = QWidget()
            row = QHBoxLayout(w)
            row.setContentsMargins(0, 0, 0, 0)
            de, te = JalaliDateEdit(), QTimeEdit()
            de.setDate(QDate.currentDate())
            te.setDisplayFormat("HH:mm")
            te.setTime(QTime.currentTime())
            if v:
                parts = val(v).split(" ", 1)
                qd = QDate.fromString(parts[0], "yyyy-MM-dd")
                if qd.isValid(): de.setDate(qd)
                if len(parts) > 1:
                    qt = QTime.fromString(parts[1][:5], "HH:mm")
                    if qt.isValid(): te.setTime(qt)
            te.setMinimumHeight(34); te.setMaximumHeight(38)
            row.addWidget(de, 2); row.addWidget(te, 1)
            w.date_edit, w.time_edit = de, te
            return self._compact_control(w, 40)
        if kind == "bool":
            w = QCheckBox("فعال")
            w.setChecked(bool(v) if v is not None else True)
            w.setMinimumHeight(26)
            w.setMaximumHeight(28)
            return w
        if kind == "memo":
            w = QTextEdit()
            w.setMinimumHeight(54)
            w.setMaximumHeight(66)
            w.setPlainText(val(v))
            return w
        if kind == "cover":
            w = QWidget()
            row = QHBoxLayout(w)
            row.setContentsMargins(0, 0, 0, 0)
            path_edit = QLineEdit(val(v))
            path_edit.setPlaceholderText("مسیر فایل تصویر جلد در ویندوز")
            path_edit.setReadOnly(True)
            browse = QPushButton("انتخاب تصویر...")
            def choose_cover():
                source, _ = QFileDialog.getOpenFileName(
                    w, "انتخاب تصویر جلد کتاب", "",
                    "تصاویر (*.jpg *.jpeg *.png *.bmp *.gif)"
                )
                if not source:
                    return
                try:
                    cover_dir = Path(self.db.db_path).parent / "Covers"
                    cover_dir.mkdir(parents=True, exist_ok=True)
                    src = Path(source)
                    destination = cover_dir / (uuid.uuid4().hex + src.suffix.lower())
                    shutil.copy2(str(src), str(destination))
                    path_edit.setText(str(destination))
                except Exception as exc:
                    QMessageBox.critical(w, "خطا در کپی تصویر", str(exc))
            browse.clicked.connect(choose_cover)
            row.addWidget(path_edit, 1)
            row.addWidget(browse)
            w.path_edit = path_edit
            return self._compact_control(w, 38)
        if kind == "int":
            w = QSpinBox(); w.setRange(0, 999999999); w.setValue(int(v or 0))
            return self._compact_control(w)
        if kind == "float":
            w = QDoubleSpinBox(); w.setRange(0, 999999999); w.setDecimals(2); w.setValue(float(v or 0))
            return self._compact_control(w)
        w = QLineEdit(val(v))
        if kind == "date": w.setPlaceholderText("YYYY-MM-DD")
        return self._compact_control(w)

    def values(self):
        out = {}
        for s in self.specs:
            key, label, kind = s[:3]
            w = self.controls[key]
            if kind in ("fk", "fk_search"):
                typed = w.currentText().strip()
                idx = w.findText(typed, Qt.MatchFixedString)
                x = w.itemData(idx) if idx >= 0 else None
                if len(s) > 3 and s[3] and x is None:
                    QMessageBox.warning(self, "انتخاب از فهرست", "لطفاً یک مورد معتبر را از فهرست پیشنهادها انتخاب کنید.")
                    w.setFocus(); return None
            elif kind == "choice": x = w.currentData()
            elif kind == "bool": x = int(w.isChecked())
            elif kind == "memo": x = w.toPlainText().strip() or None
            elif kind == "cover": x = w.path_edit.text().strip() or None
            elif kind in ("int","float"): x = w.value()
            elif kind == "date":
                x = None if w.date() == w.minimumDate() else w.date().toString("yyyy-MM-dd")
                if len(s)>3 and s[3] and not x:
                    QMessageBox.warning(self, "فیلد الزامی", "تاریخ را انتخاب کنید.")
                    w.setFocus(); return None
            elif kind == "datetime":
                x = w.date_edit.date().toString("yyyy-MM-dd") + " " + w.time_edit.time().toString("HH:mm")
            else:
                x = w.text().strip() or None
                if len(s)>3 and s[3] and not x:
                    QMessageBox.warning(self, "فیلد الزامی", "فیلد «%s» را وارد کنید." % label)
                    w.setFocus(); return None
                if kind == "date" and x:
                    try: datetime.strptime(x, "%Y-%m-%d")
                    except ValueError:
                        QMessageBox.warning(self, "قالب تاریخ", "تاریخ را به شکل YYYY-MM-DD وارد کنید.")
                        w.setFocus(); return None
            out[key] = x
        return out


class CrudPage(QWidget):
    def __init__(self, db, title, table, pk, specs, columns, parent=None):
        super().__init__(parent)
        self.db,self.title,self.table,self.pk=db,title,table,pk
        self.specs,self.columns=specs,columns
        self.setLayoutDirection(Qt.RightToLeft)
        root=QVBoxLayout(self)
        h=QLabel(title); h.setObjectName("pageTitle"); root.addWidget(h)
        bar=QHBoxLayout()
        self.search=QLineEdit(); self.search.setPlaceholderText("جستجو...")
        self.search.textChanged.connect(self.refresh)
        bar.addWidget(self.search,1)
        for text,fn in [("ثبت جدید",self.add),("ویرایش",self.edit),("حذف",self.delete),("بازخوانی",self.refresh)]:
            b=QPushButton(text); b.clicked.connect(fn); bar.addWidget(b)
        root.addLayout(bar)
        self.grid=QTableWidget(0,len(columns)+1)
        self.grid.setHorizontalHeaderLabels(["شناسه"]+[x[1] for x in columns])
        self.grid.setColumnHidden(0,True)
        self.grid.setSelectionBehavior(QTableWidget.SelectRows)
        self.grid.setSelectionMode(QTableWidget.SingleSelection)
        self.grid.setEditTriggers(QTableWidget.NoEditTriggers)
        self.grid.setAlternatingRowColors(True)
        self.grid.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.grid.doubleClicked.connect(self.edit)
        root.addWidget(self.grid,1)
        self.status=QLabel(); self.status.setObjectName("mutedLabel"); root.addWidget(self.status)
        self.refresh()

    def fetch(self, rid):
        with self.db.session() as c:
            r=c.execute('SELECT * FROM "%s" WHERE "%s"=?'%(self.table,self.pk),(rid,)).fetchone()
        return dict(r) if r else None

    def selected(self):
        row=self.grid.currentRow()
        return self.grid.item(row,0).data(Qt.UserRole) if row>=0 and self.grid.item(row,0) else None

    def refresh(self):
        if not hasattr(self,"grid"): return
        with self.db.session() as c:
            rows=c.execute('SELECT * FROM "%s" ORDER BY "%s" DESC'%(self.table,self.pk)).fetchall()
        term=normalize_search_text(self.search.text())
        if term: rows=[r for r in rows if any(term in normalize_search_text(val(r[k])) for k,_ in self.columns)]
        self.grid.setRowCount(len(rows))
        for i,r in enumerate(rows):
            it=QTableWidgetItem(val(r[self.pk])); it.setData(Qt.UserRole,r[self.pk]); self.grid.setItem(i,0,it)
            for j,(key,label) in enumerate(self.columns,1):
                self.grid.setItem(i,j,QTableWidgetItem(val(r[key]) if key in r.keys() else ""))
        self.status.setText("تعداد رکوردها: %d"%len(rows))

    def add(self):
        d=EditDialog(self.db,"ثبت "+self.title,self.specs,parent=self)
        if d.exec_()!=QDialog.Accepted:return
        values=d.values()
        if values is None:return
        keys=list(values)
        try:
            with self.db.session() as c:
                c.execute('INSERT INTO "%s" (%s) VALUES (%s)'%(self.table,",".join('"'+k+'"' for k in keys),",".join("?" for k in keys)),[values[k] for k in keys])
            self.after_change(); self.refresh()
        except Exception as e: QMessageBox.critical(self,"خطا در ثبت",str(e))

    def edit(self):
        rid=self.selected()
        if rid is None: QMessageBox.information(self,"انتخاب رکورد","ابتدا یک ردیف انتخاب کنید."); return
        d=EditDialog(self.db,"ویرایش "+self.title,self.specs,self.fetch(rid),self)
        if d.exec_()!=QDialog.Accepted:return
        values=d.values()
        if values is None:return
        keys=list(values)
        try:
            with self.db.session() as c:
                c.execute('UPDATE "%s" SET %s WHERE "%s"=?'%(self.table,",".join('"'+k+'"=?' for k in keys),self.pk),[values[k] for k in keys]+[rid])
            self.after_change(); self.refresh()
        except Exception as e: QMessageBox.critical(self,"خطا در ویرایش",str(e))

    def delete(self):
        rid=self.selected()
        if rid is None: QMessageBox.information(self,"انتخاب رکورد","ابتدا یک ردیف انتخاب کنید."); return
        if QMessageBox.question(self,"تأیید حذف","این رکورد حذف شود؟",QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:return
        try:
            with self.db.session() as c:c.execute('DELETE FROM "%s" WHERE "%s"=?'%(self.table,self.pk),(rid,))
            self.after_change(); self.refresh()
        except Exception as e: QMessageBox.critical(self,"حذف ناممکن است","این رکورد در بخش دیگری استفاده شده است.\n"+str(e))

    def after_change(self): pass


class BooksPage(CrudPage):
    def __init__(self,db):
        specs=[
            ("Title","عنوان","text",True),("ISBN","شابک","text"),("Subtitle","عنوان فرعی","text"),
            ("PublisherID","ناشر","fk",False,"Publishers","PublisherID","PublisherName"),
            ("PublicationYear","سال انتشار","int"),("Edition","نوبت چاپ","text"),("PageCount","تعداد صفحات","int"),
            ("Language","زبان","text"),("CategoryID","دسته‌بندی","fk",False,"Categories","CategoryID","CategoryName"),
            ("ShelfID","قفسه","fk",False,"Shelves","ShelfID","ShelfName"),
            ("PurchaseDate","تاریخ خرید","date"),("PurchasePrice","قیمت","float"),("CoverPath","تصویر جلد","cover"),
            ("Description","توضیحات","memo"),("Status","وضعیت","choice",False,[("موجود","available"),("امانت‌رفته","loaned")])]
        super().__init__(db,"مدیریت کتاب‌ها","Books","BookID",specs,[("Title","عنوان"),("ISBN","شابک"),("PublicationYear","سال"),("Language","زبان"),("Status","وضعیت")])
        self.grid.doubleClicked.disconnect()
        self.grid.doubleClicked.connect(self.show_details)
        self.grid.insertColumn(0)
        self.grid.setHorizontalHeaderLabels(["انتخاب", "شناسه"] + [x[1] for x in self.columns])
        self.grid.setColumnHidden(1, True)
        self.grid.setSelectionMode(QTableWidget.SingleSelection)
        self.bulk_select = QPushButton("انتخاب همه کتاب‌ها")
        self.bulk_select.clicked.connect(self.toggle_select_all)
        self.bulk_delete = QPushButton("حذف کتاب‌های تیک‌خورده")
        self.bulk_delete.clicked.connect(self.delete_checked_books)
        self.layout().insertWidget(2, self.bulk_select)
        self.layout().insertWidget(3, self.bulk_delete)
        b=QPushButton("مدیریت نویسندگان/مترجمان کتاب انتخاب‌شده")
        b.clicked.connect(self.manage_authors)
        self.layout().insertWidget(4,b)
        self.refresh()

    def selected(self):
        row = self.grid.currentRow()
        item = self.grid.item(row, 1) if row >= 0 else None
        return item.data(Qt.UserRole) if item else None

    def refresh(self):
        if not hasattr(self, "bulk_select"):
            return CrudPage.refresh(self)
        if not hasattr(self, "grid"):
            return
        with self.db.session() as c:
            rows = c.execute('SELECT * FROM "Books" ORDER BY "BookID" DESC').fetchall()
        term = normalize_search_text(self.search.text())
        if term:
            rows = [r for r in rows if any(term in normalize_search_text(val(r[k]))
                    for k, _ in self.columns)]
        self.grid.setRowCount(len(rows))
        for i, record in enumerate(rows):
            check = QTableWidgetItem()
            check.setFlags(Qt.ItemIsEnabled | Qt.ItemIsUserCheckable)
            check.setCheckState(Qt.Unchecked)
            self.grid.setItem(i, 0, check)
            identity = QTableWidgetItem(val(record["BookID"]))
            identity.setData(Qt.UserRole, record["BookID"])
            self.grid.setItem(i, 1, identity)
            for j, (key, label) in enumerate(self.columns, 2):
                self.grid.setItem(i, j, QTableWidgetItem(val(record[key]) if key in record.keys() else ""))
        self.grid.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.grid.setColumnWidth(0, 65)
        self.status.setText("تعداد کتاب‌ها: %d" % len(rows))

    def toggle_select_all(self):
        checks = [self.grid.item(row, 0) for row in range(self.grid.rowCount())]
        if not checks:
            return
        target = Qt.Unchecked if all(x.checkState() == Qt.Checked for x in checks) else Qt.Checked
        for item in checks:
            item.setCheckState(target)
        self.bulk_select.setText("لغو انتخاب همه" if target == Qt.Checked else "انتخاب همه کتاب‌ها")

    def delete_checked_books(self):
        book_ids = []
        for row in range(self.grid.rowCount()):
            check = self.grid.item(row, 0)
            identity = self.grid.item(row, 1)
            if check and identity and check.checkState() == Qt.Checked:
                book_ids.append(identity.data(Qt.UserRole))
        if not book_ids:
            QMessageBox.information(self, "انتخاب کتاب", "ابتدا یک یا چند کتاب را تیک بزن.")
            return
        answer = QMessageBox.question(
            self, "تأیید حذف گروهی",
            "آیا از حذف %d کتاب انتخاب‌شده از فهرست اصلی کتابخانه مطمئنی؟\nاین عملیات قابل بازگشت نیست." % len(book_ids),
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if answer != QMessageBox.Yes:
            return
        try:
            with self.db.session() as c:
                placeholders = ",".join("?" for _ in book_ids)
                linked = c.execute(
                    "SELECT COUNT(*) FROM Loans WHERE BookID IN (%s)" % placeholders, book_ids
                ).fetchone()[0]
                sessions = c.execute(
                    "SELECT COUNT(*) FROM ReadingSessions WHERE BookID IN (%s)" % placeholders, book_ids
                ).fetchone()[0]
                reviews = c.execute(
                    "SELECT COUNT(*) FROM Reviews WHERE BookID IN (%s)" % placeholders, book_ids
                ).fetchone()[0]
                if linked or sessions or reviews:
                    raise ValueError("بعضی کتاب‌ها سابقه امانت، مطالعه یا نقد دارند. برای حفظ سوابق، ابتدا این سوابق را تعیین تکلیف کن.")
                c.execute("DELETE FROM Books WHERE BookID IN (%s)" % placeholders, book_ids)
            self.after_change()
            self.refresh()
            self.bulk_select.setText("انتخاب همه کتاب‌ها")
            QMessageBox.information(self, "حذف انجام شد", "%d کتاب حذف شد." % len(book_ids))
        except Exception as exc:
            QMessageBox.warning(self, "حذف انجام نشد", str(exc))

    def show_details(self, index=None):
        bid = self.selected()
        if bid is None:
            return
        book = self.fetch(bid)
        if not book:
            return
        with self.db.session() as c:
            people = c.execute(
                "SELECT a.FullName, ba.Role FROM BookAuthors ba "
                "JOIN Authors a ON a.AuthorID=ba.AuthorID WHERE ba.BookID=? "
                "ORDER BY CASE ba.Role WHEN 'author' THEN 0 ELSE 1 END, a.FullName",
                (bid,)
            ).fetchall()
            pub = c.execute(
                "SELECT PublisherName FROM Publishers WHERE PublisherID=?",
                (book.get("PublisherID"),)
            ).fetchone() if book.get("PublisherID") else None
            text_row = c.execute(
                "SELECT TextContent FROM BookTexts WHERE BookID=?", (bid,)
            ).fetchone()
        authors = "، ".join(
            (("مترجم: " if r["Role"] == "translator" else "نویسنده: ") + r["FullName"])
            for r in people
        )
        from ui.book_details import BookDetailsDialog
        dialog = BookDetailsDialog(
            book, authors, pub["PublisherName"] if pub else "",
            Path(self.db.db_path).parent / "SpeechCache",
            text_row["TextContent"] if text_row and text_row["TextContent"] else None,
            self
        )
        dialog.exec_()

    def manage_authors(self):
        bid=self.selected()
        if bid is None: QMessageBox.information(self,"انتخاب کتاب","ابتدا کتاب را انتخاب کنید."); return
        with self.db.session() as c:
            authors=c.execute("SELECT AuthorID,FullName FROM Authors ORDER BY FullName").fetchall()
            existing=c.execute("SELECT AuthorID,Role FROM BookAuthors WHERE BookID=?",(bid,)).fetchall()
        dlg=QDialog(self); dlg.setWindowTitle("نویسندگان و مترجمان کتاب"); dlg.setMinimumWidth(380)
        lay=QVBoxLayout(dlg); boxes=[]
        current={(r["AuthorID"],r["Role"]) for r in existing}
        for a in authors:
            row=QHBoxLayout()
            name=QLabel(a["FullName"]); row.addWidget(name,1)
            for role,caption in [("author","نویسنده"),("translator","مترجم")]:
                cb=QCheckBox(caption); cb.setChecked((a["AuthorID"],role) in current)
                row.addWidget(cb); boxes.append((a["AuthorID"],role,cb))
            lay.addLayout(row)
        save=QPushButton("ذخیره ارتباط‌ها"); lay.addWidget(save)
        def persist():
            try:
                with self.db.session() as c:
                    c.execute("DELETE FROM BookAuthors WHERE BookID=?",(bid,))
                    for aid,role,cb in boxes:
                        if cb.isChecked(): c.execute("INSERT INTO BookAuthors(BookID,AuthorID,Role) VALUES(?,?,?)",(bid,aid,role))
                dlg.accept()
            except Exception as e: QMessageBox.critical(dlg,"خطا",str(e))
        save.clicked.connect(persist)
        if not authors: QMessageBox.information(self,"فهرست خالی","ابتدا از منوی نویسندگان و مترجمان، افراد را ثبت کنید.")
        dlg.exec_()


class LoansPage(CrudPage):
    def __init__(self,db):
        specs=[("BookID","کتاب","fk_search",True,"Books","BookID","Title"),("PersonID","امانت‌گیرنده","fk_search",True,"Persons","PersonID","FullName"),("LoanDate","تاریخ امانت","date",True),("DueDate","مهلت بازگشت","date"),("ReturnDate","تاریخ بازگشت","date"),("Notes","توضیحات","memo")]
        super().__init__(db,"امانت کتاب","Loans","LoanID",specs,[("BookID","کتاب"),("PersonID","امانت‌گیرنده"),("LoanDate","تاریخ امانت"),("DueDate","مهلت بازگشت"),("ReturnDate","تاریخ بازگشت")])
        self.on_change = None
        self.show_returned=QCheckBox("نمایش امانت‌های برگشتی")
        self.show_returned.toggled.connect(self.refresh)
        self.layout().insertWidget(2,self.show_returned)
        b=QPushButton("ثبت بازگشت کتاب انتخاب‌شده"); b.clicked.connect(self.return_book); self.layout().insertWidget(3,b)
        self.refresh()

    def refresh(self):
        if not hasattr(self,"grid") or not hasattr(self,"show_returned"): return
        with self.db.session() as c:
            sql="""SELECT l.LoanID,b.Title AS BookTitle,p.FullName AS PersonName,l.LoanDate,l.DueDate,l.ReturnDate
                   FROM Loans l JOIN Books b ON b.BookID=l.BookID JOIN Persons p ON p.PersonID=l.PersonID"""
            if not self.show_returned.isChecked(): sql += " WHERE (l.ReturnDate IS NULL OR TRIM(l.ReturnDate)='')"
            rows=c.execute(sql+" ORDER BY l.LoanID DESC").fetchall()
        term=normalize_search_text(self.search.text())
        if term: rows=[r for r in rows if any(term in normalize_search_text(val(r[k])) for k in ("BookTitle","PersonName","LoanDate","DueDate","ReturnDate"))]
        self.grid.setRowCount(len(rows))
        for i,r in enumerate(rows):
            it=QTableWidgetItem(val(r["LoanID"])); it.setData(Qt.UserRole,r["LoanID"]); self.grid.setItem(i,0,it)
            for j,k in enumerate(("BookTitle","PersonName","LoanDate","DueDate","ReturnDate"),1): self.grid.setItem(i,j,QTableWidgetItem(val(r[k])))
        self.status.setText("تعداد امانت‌های نمایش‌داده‌شده: %d"%len(rows))

    def add(self):
        d=EditDialog(self.db,"ثبت امانت",self.specs,parent=self)
        if d.exec_()!=QDialog.Accepted:return
        v=d.values()
        if v is None:return
        try:
            if not v["BookID"]: raise ValueError("ابتدا یک کتاب را جستجو و انتخاب کنید.")
            if not v["PersonID"]: raise ValueError("ابتدا امانت‌گیرنده را از فهرست انتخاب کنید.")
            with self.db.session() as c:
                active=c.execute("SELECT COUNT(*) FROM Loans WHERE BookID=? AND (ReturnDate IS NULL OR TRIM(ReturnDate)='')",(v["BookID"],)).fetchone()[0]
                if active: raise ValueError("این کتاب در حال حاضر امانت است.")
                c.execute("INSERT INTO Loans(BookID,PersonID,LoanDate,DueDate,ReturnDate,Notes) VALUES(?,?,?,?,?,?)",tuple(v[k] for k in ["BookID","PersonID","LoanDate","DueDate","ReturnDate","Notes"]))
            self.after_change(); self.refresh()
        except Exception as e: QMessageBox.critical(self,"خطا در ثبت امانت",str(e))

    def after_change(self):
        with self.db.session() as c:
            c.execute("""UPDATE Books SET Status=CASE WHEN EXISTS(
                         SELECT 1 FROM Loans l WHERE l.BookID=Books.BookID
                         AND COALESCE(TRIM(l.ReturnDate),'')='')
                         THEN 'loaned' ELSE 'available' END""")
        if callable(self.on_change):
            self.on_change()

    def return_book(self):
        lid=self.selected()
        if lid is None: QMessageBox.information(self,"انتخاب امانت","ابتدا یک امانت فعال را انتخاب کنید."); return
        dlg=QDialog(self); dlg.setWindowTitle("ثبت تاریخ بازگشت"); dlg.setLayoutDirection(Qt.RightToLeft)
        layout=QVBoxLayout(dlg); layout.addWidget(QLabel("تاریخ بازگشت را از تقویم انتخاب کنید:"))
        date_edit=JalaliDateEdit(); date_edit.setDate(QDate.currentDate()); date_edit.setMinimumHeight(34); layout.addWidget(date_edit)
        buttons=QHBoxLayout(); ok=QPushButton("ثبت بازگشت"); cancel=QPushButton("انصراف")
        ok.clicked.connect(dlg.accept); cancel.clicked.connect(dlg.reject); buttons.addWidget(ok); buttons.addWidget(cancel); layout.addLayout(buttons)
        if dlg.exec_()!=QDialog.Accepted:return
        try:
            with self.db.session() as c:
                row=c.execute("SELECT BookID,ReturnDate FROM Loans WHERE LoanID=?",(lid,)).fetchone()
                if not row:return
                if row["ReturnDate"]:raise ValueError("این امانت قبلاً برگشت داده شده است.")
                c.execute("UPDATE Loans SET ReturnDate=? WHERE LoanID=?",(date_edit.date().toString("yyyy-MM-dd"),lid))
            self.after_change(); self.refresh()
        except Exception as e: QMessageBox.critical(self,"خطا",str(e))


class RemindersPage(CrudPage):
    def __init__(self,db):
        specs=[("Title","عنوان یادآوری","text",True),("ReminderDate","تاریخ و ساعت یادآوری","datetime"),("Notes","توضیحات","memo"),("IsDone","انجام شده","bool")]
        super().__init__(db,"یادآوری‌ها","Reminders","ReminderID",specs,[("Title","عنوان"),("ReminderDate","زمان"),("Notes","توضیحات"),("IsDone","انجام شده")])
        self.timer=QTimer(self); self.timer.timeout.connect(self.check_due); self.timer.start(30000)
    def check_due(self):
        now=datetime.now().strftime("%Y-%m-%d %H:%M")
        with self.db.session() as c:
            rows=c.execute("SELECT ReminderID,Title,Notes FROM Reminders WHERE IsDone=0 AND ReminderDate IS NOT NULL AND ReminderDate<>'' AND ReminderDate<=?",(now,)).fetchall()
            for r in rows:
                QMessageBox.information(self,"یادآوری کتابخانه",r["Title"]+"\n"+val(r["Notes"]))
                c.execute("UPDATE Reminders SET IsDone=1 WHERE ReminderID=?",(r["ReminderID"],))
        if rows:self.refresh()


class QuotesPage(CrudPage):
    def __init__(self,db):
        specs=[("QuoteText","متن سخن","memo",True),("Author","گوینده / منبع","text"),("Category","دسته‌بندی","text"),("IsActive","فعال","bool")]
        super().__init__(db,"مدیریت سخن‌ها","Quotes","QuoteID",specs,[("QuoteText","متن"),("Author","گوینده"),("Category","دسته"),("IsActive","فعال")])


class SearchPage(QWidget):
    def __init__(self,db):
        super().__init__(); self.db=db; self.setLayoutDirection(Qt.RightToLeft)
        root=QVBoxLayout(self); h=QLabel("جستجوی پیشرفته"); h.setObjectName("pageTitle"); root.addWidget(h)
        bar=QHBoxLayout(); self.q=QLineEdit(); self.q.setPlaceholderText("عنوان، شابک، نویسنده، مترجم، ناشر، دسته یا زبان")
        b=QPushButton("جستجو"); b.clicked.connect(self.search); self.q.returnPressed.connect(self.search)
        bar.addWidget(self.q,1); bar.addWidget(b); root.addLayout(bar)
        self.grid=QTableWidget(0,6); self.grid.setHorizontalHeaderLabels(["شناسه","عنوان","نویسنده/مترجم","ناشر","دسته","وضعیت"]); self.grid.setColumnHidden(0,True); self.grid.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); root.addWidget(self.grid,1)
        self.info=QLabel("عبارت جستجو را وارد کنید."); root.addWidget(self.info)
    def search(self):
        needle = normalize_search_text(self.q.text())
        sql = """SELECT b.BookID,b.Title,
        COALESCE((SELECT group_concat(a.FullName || ' (' || ba.Role || ')', ', ') FROM BookAuthors ba JOIN Authors a ON a.AuthorID=ba.AuthorID WHERE ba.BookID=b.BookID),''),
        COALESCE(p.PublisherName,''),COALESCE(c.CategoryName,''),b.Status
        FROM Books b LEFT JOIN Publishers p ON p.PublisherID=b.PublisherID
        LEFT JOIN Categories c ON c.CategoryID=b.CategoryID
        ORDER BY b.Title"""
        with self.db.session() as c:
            rows = c.execute(sql).fetchall()
        if needle:
            rows = [r for r in rows if any(
                needle in normalize_search_text(val(value)) for value in r
            )]
        self.grid.setRowCount(len(rows))
        for i,r in enumerate(rows):
            for j,x in enumerate(r):
                self.grid.setItem(i,j,QTableWidgetItem(val(x)))
        self.info.setText("نتیجه: %d کتاب" % len(rows))

class ReportsPage(QWidget):
    def __init__(self,db):
        super().__init__(); self.db=db; self.setLayoutDirection(Qt.RightToLeft)
        root=QVBoxLayout(self); h=QLabel("گزارش‌های کتابخانه"); h.setObjectName("pageTitle"); root.addWidget(h)
        bar=QHBoxLayout(); b=QPushButton("به‌روزرسانی"); b.clicked.connect(self.refresh); export=QPushButton("خروجی CSV"); export.clicked.connect(self.export_csv); bar.addWidget(b); bar.addWidget(export); root.addLayout(bar)
        self.text=QTextEdit(); self.text.setReadOnly(True); root.addWidget(self.text,1); self.refresh()
    def report_rows(self):
        qs=[("کل کتاب‌ها","SELECT COUNT(*) FROM Books"),("کتاب‌های موجود","SELECT COUNT(*) FROM Books WHERE Status='available'"),("کتاب‌های امانت‌رفته","SELECT COUNT(*) FROM Books WHERE Status='loaned'"),("امانت‌های فعال","SELECT COUNT(*) FROM Loans WHERE ReturnDate IS NULL"),("اشخاص فعال","SELECT COUNT(*) FROM Persons WHERE IsActive=1"),("نویسندگان/مترجمان","SELECT COUNT(*) FROM Authors"),("جلسات مطالعه","SELECT COUNT(*) FROM ReadingSessions r WHERE NOT EXISTS (SELECT 1 FROM StudyExclusions x WHERE x.UserID=r.UserID AND x.BookID=r.BookID)"),("صفحات مطالعه‌شده","SELECT COALESCE(SUM(r.PagesRead),0) FROM ReadingSessions r WHERE NOT EXISTS (SELECT 1 FROM StudyExclusions x WHERE x.UserID=r.UserID AND x.BookID=r.BookID)"),("دسته‌بندی‌ها","SELECT COUNT(*) FROM Categories"),("قفسه‌ها","SELECT COUNT(*) FROM Shelves")]
        out=[]
        with self.db.session() as c:
            for label,sql in qs: out.append((label,c.execute(sql).fetchone()[0]))
            late=c.execute("""SELECT b.Title,p.FullName,l.DueDate FROM Loans l JOIN Books b ON b.BookID=l.BookID JOIN Persons p ON p.PersonID=l.PersonID WHERE (l.ReturnDate IS NULL OR TRIM(l.ReturnDate)='') AND l.DueDate IS NOT NULL AND l.DueDate < date('now') ORDER BY l.DueDate""").fetchall()
        return out,late
    def refresh(self):
        rows,late=self.report_rows(); lines=["گزارش وضعیت کتابخانه","====================",""]+["%s: %s"%(a,b) for a,b in rows]+["","امانت‌های دارای موعد گذشته","--------------------------"]
        lines += ["%s | %s | %s"%(r[0],r[1],r[2]) for r in late] if late else ["موردی وجود ندارد."]
        self.text.setPlainText("\n".join(lines))
    def export_csv(self):
        path,_=QFileDialog.getSaveFileName(self,"ذخیره گزارش","","CSV (*.csv)")
        if not path:return
        rows,late=self.report_rows()
        try:
            with open(path,"w",newline="",encoding="utf-8-sig") as f:
                w=csv.writer(f); w.writerow(["عنوان گزارش","مقدار"]); w.writerows(rows)
                w.writerow([]); w.writerow(["کتاب","امانت‌گیرنده","موعد بازگشت"]); w.writerows([tuple(x) for x in late])
            QMessageBox.information(self,"انجام شد","گزارش ذخیره شد.")
        except Exception as e: QMessageBox.critical(self,"خطا",str(e))


class SettingsPage(QWidget):
    def __init__(self,db,db_path):
        super().__init__(); self.db=db; self.db_path=Path(db_path); self.setLayoutDirection(Qt.RightToLeft)
        root=QVBoxLayout(self); h=QLabel("تنظیمات و پشتیبان‌گیری"); h.setObjectName("pageTitle"); root.addWidget(h)
        self.settings=CrudPage(db,"تنظیمات","Settings","SettingKey",[("SettingKey","کلید","text",True),("SettingValue","مقدار","memo")],[("SettingKey","کلید"),("SettingValue","مقدار")])
        root.addWidget(self.settings,1)
        row=QHBoxLayout()
        backup=QPushButton("تهیه نسخه پشتیبان از دیتابیس"); backup.clicked.connect(self.backup)
        restore=QPushButton("بازیابی نسخه پشتیبان"); restore.clicked.connect(self.restore)
        row.addWidget(backup); row.addWidget(restore); root.addLayout(row)
        note=QLabel("پیشنهاد: پیش از بازیابی، برنامه را ببندید و یک نسخه پشتیبان جداگانه نگه دارید. تاریخ‌های این نسخه با قالب میلادی YYYY-MM-DD ثبت می‌شوند.")
        note.setWordWrap(True); note.setObjectName("mutedLabel"); root.addWidget(note)
    def backup(self):
        path,_=QFileDialog.getSaveFileName(self,"ذخیره نسخه پشتیبان","HomeLib_backup.db","SQLite (*.db)")
        if not path:return
        try: shutil.copy2(str(self.db_path),path); QMessageBox.information(self,"پشتیبان","نسخه پشتیبان ذخیره شد.")
        except Exception as e: QMessageBox.critical(self,"خطا",str(e))
    def restore(self):
        path,_=QFileDialog.getOpenFileName(self,"انتخاب نسخه پشتیبان","","SQLite (*.db)")
        if not path:return
        if QMessageBox.question(self,"تأیید بازیابی","اطلاعات فعلی با نسخه انتخاب‌شده جایگزین شود؟",QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:return
        try:
            safety = str(self.db_path) + ".before_restore_" + datetime.now().strftime("%Y%m%d_%H%M%S")
            shutil.copy2(str(self.db_path), safety)
            shutil.copy2(path, str(self.db_path))
            QMessageBox.information(self,"بازیابی انجام شد","نسخه پشتیبان بازیابی شد.\nیک نسخه ایمنی نیز در کنار دیتابیس ذخیره شد.\nلطفاً برنامه را ببندید و دوباره اجرا کنید.")
        except Exception as e:
            QMessageBox.critical(self,"خطا در بازیابی",str(e))



class ReadingPage(QWidget):
    def __init__(self, db):
        super().__init__()
        self.setLayoutDirection(Qt.RightToLeft)
        root = QVBoxLayout(self)
        h = QLabel("مدیریت مطالعه و نقد کتاب")
        h.setObjectName("pageTitle")
        root.addWidget(h)
        tabs = QTabWidget()
        sessions = CrudPage(db, "جلسات مطالعه", "ReadingSessions", "SessionID",
            [("BookID","کتاب","fk",True,"Books","BookID","Title"),
             ("PersonID","شخص","fk_search",False,"Persons","PersonID","FullName"),
             ("SessionDate","تاریخ مطالعه","date",True),
             ("PagesRead","تعداد صفحات خوانده‌شده","int"),
             ("StartPage","از صفحه","int"),("EndPage","تا صفحه","int"),
             ("Notes","یادداشت","memo")],
            [("BookID","شناسه کتاب"),("PersonID","شناسه شخص"),("SessionDate","تاریخ"),
             ("PagesRead","صفحات خوانده‌شده"),("StartPage","از صفحه"),("EndPage","تا صفحه")])
        reviews = CrudPage(db, "نقد و امتیاز کتاب‌ها", "Reviews", "ReviewID",
            [("BookID","کتاب","fk",True,"Books","BookID","Title"),
             ("PersonID","شخص","fk",False,"Persons","PersonID","FullName"),
             ("Rating","امتیاز از ۱ تا ۵","choice",True,[("۱","1"),("۲","2"),("۳","3"),("۴","4"),("۵","5")]),("ReviewText","متن نقد","memo")],
            [("BookID","شناسه کتاب"),("PersonID","شناسه شخص"),("Rating","امتیاز"),("ReviewText","نقد")])
        tabs.addTab(sessions, "جلسات مطالعه")
        tabs.addTab(reviews, "نقد و امتیاز")
        root.addWidget(tabs)


def build_pages(db, db_path, current_user=None):
    from ui.reading_features import StudyPage, StatisticsPage, BookRoulettePage
    return [
        ("مدیریت کتاب‌ها",BooksPage(db)),
        ("نویسندگان و مترجمان",CrudPage(db,"نویسندگان و مترجمان","Authors","AuthorID",[("FullName","نام کامل","text",True),("Biography","زندگی‌نامه / توضیحات","memo")],[("FullName","نام"),("Biography","توضیحات")])),
        ("دسته‌بندی و قفسه‌ها",CatalogPage(db)),
        ("اشخاص",CrudPage(db,"اشخاص","Persons","PersonID",[("FullName","نام کامل","text",True),("Phone","تلفن","text"),("Email","ایمیل","text"),("Notes","یادداشت","memo"),("IsActive","فعال","bool")],[("FullName","نام"),("Phone","تلفن"),("Email","ایمیل"),("IsActive","فعال")])),
        ("امانت کتاب",LoansPage(db)),
        ("مدیریت مطالعه",StudyPage(db,current_user)),
        ("نقد و امتیاز کتاب‌ها",CrudPage(db,"نقد و امتیاز کتاب‌ها","Reviews","ReviewID",
            [("BookID","کتاب","fk_search",True,"Books","BookID","Title"),
             ("PersonID","شخص","fk",False,"Persons","PersonID","FullName"),
             ("Rating","امتیاز از ۱ تا ۵","choice",True,[("۱","1"),("۲","2"),("۳","3"),("۴","4"),("۵","5")]),
             ("ReviewText","متن نقد","memo")],
            [("BookID","شناسه کتاب"),("PersonID","شناسه شخص"),("Rating","امتیاز"),("ReviewText","نقد")])),
        ("آمار و رتبه‌بندی",StatisticsPage(db,current_user)),
        ("قرعه‌کشی کتاب",BookRoulettePage(db,current_user)),
        ("جستجوی پیشرفته",SearchPage(db)),
        ("گزارش‌ها",ReportsPage(db)),
        ("یادآوری‌ها",RemindersPage(db)),
        ("سخن‌های کتابخانه",QuotesPage(db)),
        ("تنظیمات",SettingsPage(db,db_path))
    ]


class CatalogPage(QWidget):
    def __init__(self,db):
        super().__init__(); self.setLayoutDirection(Qt.RightToLeft)
        root=QVBoxLayout(self); h=QLabel("دسته‌بندی، قفسه‌ها و ناشران"); h.setObjectName("pageTitle"); root.addWidget(h)
        tabs=QTabWidget()
        tabs.addTab(CrudPage(db,"دسته‌بندی‌ها","Categories","CategoryID",[("CategoryName","نام دسته‌بندی","text",True),("ParentCategoryID","دسته والد","fk",False,"Categories","CategoryID","CategoryName")],[("CategoryName","نام"),("ParentCategoryID","دسته والد")]),"دسته‌بندی‌ها")
        tabs.addTab(CrudPage(db,"قفسه‌ها","Shelves","ShelfID",[("LibraryName","نام کتابخانه","text",True),("ShelfName","نام قفسه","text",True),("ShelfNumber","شماره قفسه","text"),("Description","توضیحات","memo")],[("LibraryName","کتابخانه"),("ShelfName","قفسه"),("ShelfNumber","شماره"),("Description","توضیحات")]),"قفسه‌ها")
        tabs.addTab(CrudPage(db,"ناشران","Publishers","PublisherID",[("PublisherName","نام ناشر","text",True)],[("PublisherName","نام ناشر")]),"ناشران")
        root.addWidget(tabs)
