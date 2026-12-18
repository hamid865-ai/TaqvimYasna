# -*- coding: utf-8 -*-
"""Per-user reading timer, quizzes, statistics and ranking for HomeLib."""
import random
import re
import shutil
import zipfile
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime, date, timedelta
from PyQt5.QtWidgets import QFileDialog
from config import DATA_DIR
from ui.search_widgets import attach_persian_prefix_search
from PyQt5.QtCore import Qt, QTimer, QRectF
from PyQt5.QtGui import QPainter, QColor, QPen, QFont
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox,
    QSpinBox, QTextEdit, QMessageBox, QDialog, QFormLayout, QLineEdit,
    QRadioButton, QButtonGroup, QGroupBox, QScrollArea, QGridLayout,
    QTableWidget, QTableWidgetItem, QHeaderView, QProgressBar
)


def fmt_duration(seconds):
    seconds = max(0, int(seconds or 0))
    hours, rem = divmod(seconds, 3600)
    minutes = rem // 60
    return "%02d:%02d:%02d" % (hours, minutes, rem % 60)


def user_metrics(db, user_id):
    with db.session() as c:
        row = c.execute(
            """SELECT COALESCE(SUM(DurationSeconds),0) AS seconds,
                      COALESCE(SUM(PagesRead),0) AS pages,
                      COALESCE(SUM(CASE WHEN DurationSeconds>0 THEN PagesRead ELSE 0 END),0) AS timed_pages,
                      COUNT(*) AS sessions
               FROM ReadingSessions r WHERE r.UserID=?
                 AND NOT EXISTS (SELECT 1 FROM StudyExclusions x
                                 WHERE x.UserID=r.UserID AND x.BookID=r.BookID)""", (user_id,)
        ).fetchone()
        completed = c.execute(
            """SELECT COUNT(*) FROM UserBookProgress p WHERE p.UserID=? AND p.Status='completed'
               AND NOT EXISTS (SELECT 1 FROM StudyExclusions x
                               WHERE x.UserID=p.UserID AND x.BookID=p.BookID)""",
            (user_id,)
        ).fetchone()[0]
        active_days = c.execute(
            """SELECT COUNT(DISTINCT SessionDate) FROM ReadingSessions
               WHERE UserID=? AND SessionDate>=? AND DurationSeconds>0
                 AND NOT EXISTS (SELECT 1 FROM StudyExclusions x
                                 WHERE x.UserID=ReadingSessions.UserID
                                   AND x.BookID=ReadingSessions.BookID)""",
            (user_id, (date.today() - timedelta(days=29)).isoformat())
        ).fetchone()[0]
        first_quiz = c.execute(
            """SELECT AVG(q.Score) FROM QuizAttempts q
               WHERE q.UserID=?
                 AND NOT EXISTS (SELECT 1 FROM StudyExclusions x
                                 WHERE x.UserID=q.UserID AND x.BookID=q.BookID)
                 AND q.AttemptID=(
                 SELECT MIN(q2.AttemptID) FROM QuizAttempts q2
                 WHERE q2.UserID=q.UserID AND q2.BookID=q.BookID
               )""", (user_id,)
        ).fetchone()[0]
    seconds = int(row["seconds"] or 0)
    pages = int(row["pages"] or 0)
    hours = seconds / 3600.0
    timed_pages = int(row["timed_pages"] or 0)
    speed = (timed_pages / hours) if hours > 0 else 0.0
    quiz_avg = float(first_quiz or 0)
    duration_points = min(hours / 40.0, 1.0) * 15.0
    consistency_points = min(active_days / 20.0, 1.0) * 10.0
    speed_points = min(speed / 30.0, 1.0) * 15.0
    books_points = min(completed / 10.0, 1.0) * 25.0
    quiz_points = min(quiz_avg / 100.0, 1.0) * 35.0
    score = round(duration_points + consistency_points + speed_points +
                  books_points + quiz_points, 1)
    return {
        "seconds": seconds, "pages": pages, "sessions": int(row["sessions"] or 0),
        "completed": int(completed), "active_days": int(active_days),
        "speed": speed, "quiz_avg": quiz_avg, "score": min(score, 100.0),
        "duration_points": duration_points, "consistency_points": consistency_points,
        "speed_points": speed_points, "books_points": books_points,
        "quiz_points": quiz_points
    }


class _HtmlTextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        value = data.strip()
        if value:
            self.parts.append(value)


def extract_book_text(file_path):
    path = Path(file_path)
    suffix = path.suffix.lower()
    if suffix == ".txt":
        raw = path.read_bytes()
        try:
            return raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            return raw.decode("cp1256", "replace")
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError:
            raise ValueError("برای خواندن PDF، کتابخانه pypdf نصب نشده است.")
        reader = PdfReader(str(path))
        if reader.is_encrypted:
            try:
                reader.decrypt("")
            except Exception:
                raise ValueError("این فایل PDF رمزگذاری شده است.")
        return "\n".join((page.extract_text() or "") for page in reader.pages)
    if suffix == ".epub":
        pieces = []
        with zipfile.ZipFile(str(path), "r") as archive:
            names = sorted(n for n in archive.namelist()
                           if n.lower().endswith((".xhtml", ".html", ".htm")))
            for name in names:
                parser = _HtmlTextExtractor()
                parser.feed(archive.read(name).decode("utf-8", "replace"))
                pieces.extend(parser.parts)
        return "\n".join(pieces)
    raise ValueError("فقط فایل‌های PDF، EPUB و TXT پشتیبانی می‌شوند.")


def import_book_text(db, book_id, file_path):
    text = extract_book_text(file_path)
    text = text.strip()
    if len(text) < 100:
        raise ValueError("متن قابل استفاده‌ای از فایل استخراج نشد. اگر PDF اسکن‌شده است، فعلاً نیاز به OCR دارد.")
    if len(text) > 12000000:
        text = text[:12000000]
    source = Path(file_path)
    folder = DATA_DIR / "book_texts"
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / ("book_%s_%s%s" % (
        book_id, datetime.now().strftime("%Y%m%d_%H%M%S"), source.suffix.lower()
    ))
    shutil.copy2(str(source), str(target))
    with db.session() as c:
        c.execute(
            """INSERT OR REPLACE INTO BookTexts
               (BookID,FilePath,SourceFormat,TextContent,CharacterCount,ImportedAt)
               VALUES(?,?,?,?,?,?)""",
            (book_id, str(target), source.suffix.lower().lstrip("."),
             text, len(text), datetime.now().isoformat(timespec="seconds"))
        )
    return len(text), str(target)




PERSIAN_STOP_WORDS = set((
    "برای", "این", "آنها", "آنچه", "همه", "بسیار", "بوده", "بودند",
    "است", "هست", "هستم", "هستند", "شد", "شده", "شوند", "شود",
    "کرد", "کرده", "کنند", "کند", "می", "از", "به", "در", "با",
    "را", "که", "و", "یا", "اما", "اگر", "تا", "بر", "پس",
    "یک", "دو", "سه", "من", "تو", "او", "ما", "شما", "وی",
    "های", "هایی", "تر", "ترین", "هم", "نیز", "نه", "هر",
    "چه", "چون", "همان", "چنین", "همین", "آن", "اینها"
))


def generate_text_quiz(db, book_id):
    """Create ten grounded cloze questions using words from the imported book text."""
    with db.session() as c:
        source = c.execute(
            "SELECT TextContent FROM BookTexts WHERE BookID=?", (book_id,)
        ).fetchone()
        if not source:
            raise ValueError("ابتدا فایل متن کتاب را وارد کنید.")
        existing_words = c.execute(
            "SELECT QuestionID FROM QuizQuestions WHERE BookID=? AND IsActive=1",
            (book_id,)
        ).fetchall()
    text = source["TextContent"]
    sentences = [s.strip() for s in re.split(r"[.!؟؛\n]+", text) if s.strip()]
    vocabulary = set()
    for sentence in sentences:
        for word in re.findall(r"[\w‌]+", sentence, re.UNICODE):
            clean = word.strip()
            if len(clean) >= 4 and clean not in PERSIAN_STOP_WORDS and not clean.isdigit():
                vocabulary.add(clean)
    vocabulary = list(vocabulary)
    if len(vocabulary) < 14:
        raise ValueError("متن واردشده برای ساخت آزمون خودکار کافی نیست.")
    candidates = []
    used_targets = set()
    for sentence in sentences:
        words = re.findall(r"[\w‌]+", sentence, re.UNICODE)
        eligible = [w for w in words if len(w) >= 4 and
                    w not in PERSIAN_STOP_WORDS and not w.isdigit() and
                    w not in used_targets]
        if len(words) < 7 or not eligible:
            continue
        target = random.choice(eligible)
        used_targets.add(target)
        distractors = [w for w in vocabulary if w != target and
                       abs(len(w) - len(target)) <= 3 and w not in words]
        if len(distractors) < 3:
            distractors = [w for w in vocabulary if w != target and w not in words]
        if len(distractors) < 3:
            continue
        choices = random.sample(distractors, 3) + [target]
        random.shuffle(choices)
        masked = re.sub(r"(?<!\w)" + re.escape(target) + r"(?!\w)", "□□□□", sentence, count=1)
        if len(masked) > 280:
            masked = masked[:277] + "..."
        candidates.append((
            "در جمله زیر، کدام واژه جای خالی را پر می‌کند؟\n" + masked,
            choices, "ABCD"[choices.index(target)]
        ))
        if len(candidates) == 10:
            break
    if len(candidates) < 10:
        raise ValueError("از متن این کتاب فقط %d سؤال مناسب ساخته شد؛ متن کامل‌تری وارد کنید." % len(candidates))
    with db.session() as c:
        c.execute("UPDATE QuizQuestions SET IsActive=0 WHERE BookID=?", (book_id,))
        c.executemany(
            """INSERT INTO QuizQuestions
               (BookID,QuestionText,OptionA,OptionB,OptionC,OptionD,
                CorrectOption,Explanation,IsActive)
               VALUES(?,?,?,?,?,?,?, ?,1)""",
            [(book_id, question, choices[0], choices[1], choices[2], choices[3],
              correct, "پاسخ درست همان واژه‌ای است که در جمله متن واردشده آمده است.")
             for question, choices, correct in candidates]
        )
    return len(candidates)


class BarChart(QWidget):
    def __init__(self, title="زمان مطالعه در هفت روز اخیر", parent=None):
        super().__init__(parent)
        self.title = title
        self.values = []
        self.setMinimumHeight(220)

    def set_values(self, values):
        self.values = values or []
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor("#f8f6f0"))
        painter.setPen(QColor("#173b58"))
        painter.setFont(QFont("Tahoma", 10, QFont.Bold))
        painter.drawText(12, 22, self.title)
        if not self.values:
            painter.setPen(QColor("#667788"))
            painter.drawText(self.rect(), Qt.AlignCenter, "هنوز اطلاعاتی برای نمایش وجود ندارد.")
            return
        left, right, top, bottom = 42, self.width() - 18, 42, self.height() - 38
        max_value = max([v[1] for v in self.values] + [1])
        painter.setPen(QPen(QColor("#d9e0e5"), 1))
        for i in range(5):
            y = bottom - (bottom - top) * i / 4.0
            painter.drawLine(left, int(y), right, int(y))
        count = len(self.values)
        slot = (right - left) / float(max(count, 1))
        bar_width = min(34, slot * 0.55)
        for i, (label, value) in enumerate(self.values):
            x = left + slot * i + (slot - bar_width) / 2.0
            height = (bottom - top) * value / float(max_value)
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor("#c99a36"))
            painter.drawRoundedRect(QRectF(x, bottom - height, bar_width, height), 4, 4)
            painter.setPen(QColor("#173b58"))
            painter.setFont(QFont("Tahoma", 8))
            painter.drawText(QRectF(left + slot*i, bottom + 5, slot, 20),
                             Qt.AlignHCenter | Qt.AlignTop, label)
            if value:
                painter.drawText(QRectF(x - 8, bottom - height - 18, bar_width + 16, 16),
                                 Qt.AlignCenter, str(int(value)))


class QuestionEntryDialog(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("ثبت آزمون ده‌سؤالی برای کتاب")
        self.setMinimumSize(760, 700)
        self.setLayoutDirection(Qt.RightToLeft)
        root = QVBoxLayout(self)
        form = QFormLayout()
        self.book = QComboBox()
        attach_persian_prefix_search(self.book)
        with db.session() as c:
            books = c.execute("SELECT BookID,Title FROM Books ORDER BY Title").fetchall()
        for book in books:
            self.book.addItem(book["Title"], book["BookID"])
        form.addRow("کتاب:", self.book)
        root.addLayout(form)
        note = QLabel("برای هر سؤال، چهار گزینه و پاسخ درست را وارد کنید. سؤال‌ها به‌صورت مشترک برای آزمون همان کتاب ذخیره می‌شوند.")
        note.setWordWrap(True)
        root.addWidget(note)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        grid = QGridLayout(body)
        self.entries = []
        for i in range(10):
            group = QGroupBox("سؤال %d" % (i + 1))
            layout = QFormLayout(group)
            question = QLineEdit()
            options = [QLineEdit() for _ in range(4)]
            correct = QComboBox()
            for letter in ("A", "B", "C", "D"):
                correct.addItem("گزینه " + letter, letter)
            explanation = QLineEdit()
            layout.addRow("متن سؤال:", question)
            for j, field in enumerate(options):
                layout.addRow("گزینه " + "ABCD"[j] + ":", field)
            layout.addRow("پاسخ درست:", correct)
            layout.addRow("توضیح پاسخ (اختیاری):", explanation)
            grid.addWidget(group, i, 0)
            self.entries.append((question, options, correct, explanation))
        scroll.setWidget(body)
        root.addWidget(scroll, 1)
        buttons = QHBoxLayout()
        save = QPushButton("ذخیره ۱۰ سؤال")
        cancel = QPushButton("انصراف")
        save.clicked.connect(self.save)
        cancel.clicked.connect(self.reject)
        buttons.addWidget(save)
        buttons.addWidget(cancel)
        root.addLayout(buttons)

    def save(self):
        if self.book.currentData() is None:
            QMessageBox.warning(self, "کتاب", "ابتدا کتاب را ثبت کنید.")
            return
        data = []
        for i, entry in enumerate(self.entries):
            question, options, correct, explanation = entry
            values = [question.text().strip()] + [x.text().strip() for x in options]
            if not all(values):
                QMessageBox.warning(self, "سؤال ناقص", "متن سؤال و هر چهار گزینه در سؤال %d الزامی است." % (i + 1))
                return
            data.append((self.book.currentData(), values[0], values[1], values[2],
                         values[3], values[4], correct.currentData(),
                         explanation.text().strip() or None))
        try:
            with self.db.session() as c:
                c.execute("UPDATE QuizQuestions SET IsActive=0 WHERE BookID=?",
                          (self.book.currentData(),))
                c.executemany(
                    """INSERT INTO QuizQuestions
                       (BookID,QuestionText,OptionA,OptionB,OptionC,OptionD,CorrectOption,Explanation,IsActive)
                       VALUES(?,?,?,?,?,?,?,?,1)""", data
                )
            self.accept()
        except Exception as exc:
            QMessageBox.critical(self, "خطا در ذخیره سؤال‌ها", str(exc))


class QuizDialog(QDialog):
    def __init__(self, db, user, book_id, book_title, parent=None):
        super().__init__(parent)
        self.db, self.user, self.book_id = db, user, book_id
        self.setWindowTitle("آزمون کتاب: " + book_title)
        self.setMinimumSize(720, 680)
        self.setLayoutDirection(Qt.RightToLeft)
        with db.session() as c:
            rows = c.execute(
                """SELECT * FROM QuizQuestions WHERE BookID=? AND IsActive=1
                   ORDER BY QuestionID""", (book_id,)
            ).fetchall()
        self.questions = list(rows)
        if len(self.questions) > 10:
            self.questions = random.sample(self.questions, 10)
        root = QVBoxLayout(self)
        title = QLabel("آزمون ده‌سؤالی | " + book_title)
        title.setObjectName("pageTitle")
        root.addWidget(title)
        self.groups = []
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        layout = QVBoxLayout(body)
        for index, question in enumerate(self.questions):
            group = QGroupBox("%d) %s" % (index + 1, question["QuestionText"]))
            group.setStyleSheet("QGroupBox{font-weight:bold;color:#173b58;margin-top:8px;}")
            inner = QVBoxLayout(group)
            buttons = QButtonGroup(group)
            for letter, text in zip(("A", "B", "C", "D"),
                                    (question["OptionA"], question["OptionB"],
                                     question["OptionC"], question["OptionD"])):
                radio = QRadioButton("%s) %s" % (letter, text))
                buttons.addButton(radio)
                inner.addWidget(radio)
            self.groups.append((question, buttons))
            layout.addWidget(group)
        scroll.setWidget(body)
        root.addWidget(scroll, 1)
        self.submit_button = QPushButton("ثبت پاسخ‌ها و مشاهده نتیجه")
        self.submit_button.clicked.connect(self.submit)
        root.addWidget(self.submit_button)

    def submit(self):
        answers = []
        unanswered = 0
        correct_count = 0
        for question, group in self.groups:
            selected = group.checkedButton()
            value = None
            if selected:
                value = selected.text().split(")", 1)[0].strip()
            else:
                unanswered += 1
            is_correct = int(value == question["CorrectOption"])
            correct_count += is_correct
            answers.append((question["QuestionID"], value, is_correct))
        if unanswered and QMessageBox.question(
            self, "پاسخ ناقص", "%d سؤال بدون پاسخ مانده است. آزمون ثبت شود؟" % unanswered,
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        ) != QMessageBox.Yes:
            return
        total = len(self.questions)
        score = (correct_count / float(total) * 100.0) if total else 0
        try:
            with self.db.session() as c:
                cur = c.execute(
                    """INSERT INTO QuizAttempts(UserID,BookID,CorrectCount,TotalQuestions,Score)
                       VALUES(?,?,?,?,?)""",
                    (self.user["UserID"], self.book_id, correct_count, total, score)
                )
                attempt_id = cur.lastrowid
                c.executemany(
                    """INSERT INTO QuizAnswers(AttemptID,QuestionID,SelectedOption,IsCorrect)
                       VALUES(?,?,?,?)""",
                    [(attempt_id,) + x for x in answers]
                )
            QMessageBox.information(
                self, "نتیجه آزمون",
                "نتیجه شما: %d از %d پاسخ درست\nنمره: %.1f از ۱۰۰\n\n"
                "فقط نخستین آزمون هر کتاب در امتیاز رتبه‌بندی لحاظ می‌شود."
                % (correct_count, total, score)
            )
            self.accept()
        except Exception as exc:
            QMessageBox.critical(self, "خطا", str(exc))


class StudyPage(QWidget):
    def __init__(self, db, user):
        super().__init__()
        self.db, self.user = db, user
        self.elapsed = 0
        self.started_at = None
        self.running = False
        self.setLayoutDirection(Qt.RightToLeft)
        root = QVBoxLayout(self)
        title = QLabel("ثبت مطالعه و آزمون کتاب")
        title.setObjectName("pageTitle")
        root.addWidget(title)
        form = QHBoxLayout()
        self.book = QComboBox()
        attach_persian_prefix_search(self.book)
        self.start_page = QSpinBox()
        self.start_page.setRange(0, 1000000)
        self.start_page.setValue(1)
        self.end_page = QSpinBox()
        self.end_page.setRange(0, 1000000)
        self.notes = QTextEdit()
        self.notes.setMaximumHeight(65)
        form.addWidget(QLabel("کتاب:"))
        form.addWidget(self.book, 3)
        form.addWidget(QLabel("از صفحه:"))
        form.addWidget(self.start_page, 1)
        form.addWidget(QLabel("تا صفحه:"))
        form.addWidget(self.end_page, 1)
        root.addLayout(form)
        root.addWidget(QLabel("یادداشت این جلسه:"))
        root.addWidget(self.notes)
        timer_box = QGroupBox("زمان‌سنج مطالعه فعال")
        timer_layout = QVBoxLayout(timer_box)
        self.clock = QLabel("۰۰:۰۰:۰۰")
        self.clock.setAlignment(Qt.AlignCenter)
        self.clock.setStyleSheet("font-size:30pt;font-weight:bold;color:#d6b56d;")
        timer_layout.addWidget(self.clock)
        buttons = QHBoxLayout()
        self.start_button = QPushButton("شروع مطالعه")
        self.pause_button = QPushButton("مکث")
        self.finish_button = QPushButton("پایان و ذخیره جلسه")
        self.remove_book_button = QPushButton("حذف کتاب از فهرست مطالعه")
        self.remove_book_button.clicked.connect(self.remove_current_book)
        self.pause_button.setEnabled(False)
        self.finish_button.setEnabled(False)
        self.start_button.clicked.connect(self.start)
        self.pause_button.clicked.connect(self.pause_resume)
        self.finish_button.clicked.connect(self.finish)
        buttons.addWidget(self.start_button)
        buttons.addWidget(self.pause_button)
        buttons.addWidget(self.finish_button)
        buttons.addWidget(self.remove_book_button)
        timer_layout.addLayout(buttons)
        root.addWidget(timer_box)
        actions = QHBoxLayout()
        self.import_text_button = QPushButton("واردکردن متن کتاب")
        self.view_text_button = QPushButton("نمایش متن واردشده")
        self.generate_button = QPushButton("ساخت خودکار ۱۰ سؤال")
        self.generate_button.clicked.connect(self.generate_questions)
        self.import_text_button.clicked.connect(self.import_text)
        self.view_text_button.clicked.connect(self.view_text)
        actions.addWidget(self.import_text_button)
        actions.addWidget(self.view_text_button)
        actions.addWidget(self.generate_button)
        complete = QPushButton("اتمام مطالعه این کتاب")
        quiz = QPushButton("شرکت در آزمون کتاب")
        questions = QPushButton("ثبت / جایگزینی ۱۰ سؤال آزمون")
        complete.clicked.connect(self.complete_book)
        quiz.clicked.connect(self.take_quiz)
        questions.clicked.connect(self.add_questions)
        actions.addWidget(complete)
        actions.addWidget(quiz)
        actions.addWidget(questions)
        root.addLayout(actions)
        self.status = QLabel("زمان فقط هنگام فعال‌بودن زمان‌سنج محاسبه می‌شود؛ مکث‌ها جزو زمان مطالعه نیستند.")
        self.status.setWordWrap(True)
        root.addWidget(self.status)
        history_title = QLabel("آخرین جلسات مطالعه من")
        history_title.setObjectName("pageTitle")
        root.addWidget(history_title)
        self.history = QTableWidget(0, 5)
        self.history.setHorizontalHeaderLabels(["کتاب", "تاریخ", "صفحات", "زمان فعال", "صفحه در ساعت"])
        self.history.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.history.setEditTriggers(QTableWidget.NoEditTriggers)
        self.history.setMaximumHeight(210)
        root.addWidget(self.history)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.refresh_books()
        self.refresh_history()

    def refresh_books(self):
        current = self.book.currentData() if hasattr(self, "book") else None
        self.book.clear()
        proxy = getattr(self.book, "_persian_search_proxy", None)
        if proxy is not None:
            proxy.set_query("")
        with self.db.session() as c:
            rows = c.execute("""SELECT b.BookID,b.Title FROM Books b
                            WHERE NOT EXISTS (SELECT 1 FROM StudyExclusions x
                                              WHERE x.UserID=? AND x.BookID=b.BookID)
                            ORDER BY b.Title""", (self.user["UserID"],)).fetchall()
        for row in rows:
            self.book.addItem(row["Title"], row["BookID"])
        idx = self.book.findData(current)
        if idx >= 0:
            self.book.setCurrentIndex(idx)

    def remove_current_book(self):
        book_id = self.book.currentData()
        if book_id is None:
            QMessageBox.information(self, "انتخاب کتاب", "ابتدا کتاب موردنظر را انتخاب کنید.")
            return
        if self.started_at is not None or self.running:
            QMessageBox.warning(self, "جلسه فعال", "ابتدا جلسه مطالعه را پایان دهید یا آن را لغو کنید؛ هنگام فعال بودن زمان‌سنج حذف مجاز نیست.")
            return
        title = self.book.currentText()
        answer = QMessageBox.question(
            self, "حذف از فهرست مطالعه",
            "کتاب «%s» از فهرست مطالعه این کاربر حذف شود؟\n\n"
            "سوابق زمان، صفحات و آزمون این کتاب در گزارش‌ها و امتیازدهی محاسبه نخواهد شد. "
            "اطلاعات خام برای حفظ سابقه در پایگاه داده باقی می‌ماند." % title,
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if answer != QMessageBox.Yes:
            return
        try:
            with self.db.session() as c:
                c.execute(
                    """INSERT OR IGNORE INTO StudyExclusions(UserID,BookID)
                       VALUES(?,?)""",
                    (self.user["UserID"], book_id)
                )
                c.execute(
                    """UPDATE BookSelections SET Status='rejected'
                       WHERE UserID=? AND BookID=? AND Status IN ('selected','completed')""",
                    (self.user["UserID"], book_id)
                )
                c.execute(
                    "DELETE FROM UserBookProgress WHERE UserID=? AND BookID=?",
                    (self.user["UserID"], book_id)
                )
            self.refresh_books()
            self.refresh_history()
            self.status.setText("کتاب از فهرست مطالعه حذف شد و آمار و امتیاز آن دیگر محاسبه نمی‌شود.")
            QMessageBox.information(self, "حذف انجام شد", "کتاب از فهرست مطالعه حذف شد.")
        except Exception as exc:
            QMessageBox.critical(self, "خطا در حذف کتاب", str(exc))

    def start(self):
        if self.book.currentData() is None:
            QMessageBox.information(self, "انتخاب کتاب", "ابتدا کتابی را انتخاب کنید.")
            return
        if not self.running and self.started_at is None:
            self.started_at = datetime.now()
            self.elapsed = 0
        self.running = True
        self.timer.start(1000)
        self.start_button.setEnabled(False)
        self.pause_button.setEnabled(True)
        self.finish_button.setEnabled(True)
        self.book.setEnabled(False)
        self.status.setText("مطالعه در حال ثبت است. با مکث، زمان استراحت محاسبه نمی‌شود.")

    def tick(self):
        self.elapsed += 1
        self.clock.setText(fmt_duration(self.elapsed))

    def pause_resume(self):
        if self.running:
            self.timer.stop()
            self.running = False
            self.pause_button.setText("ادامه مطالعه")
            self.status.setText("زمان‌سنج متوقف است؛ برای ادامه روی «ادامه مطالعه» بزنید.")
        else:
            self.running = True
            self.timer.start(1000)
            self.pause_button.setText("مکث")
            self.status.setText("مطالعه ادامه دارد.")

    def finish(self):
        if self.running:
            self.timer.stop()
        self.running = False
        book_id = self.book.currentData()
        start_page = self.start_page.value()
        end_page = self.end_page.value()
        if end_page and end_page < start_page:
            QMessageBox.warning(self, "صفحات", "صفحه پایانی نمی‌تواند از صفحه آغازین کمتر باشد.")
            if self.started_at:
                self.timer.start(1000)
                self.running = True
            return
        pages = max(0, end_page - start_page + (1 if end_page else 0))
        ended = datetime.now()
        try:
            with self.db.session() as c:
                c.execute(
                    """INSERT INTO ReadingSessions
                       (BookID,PersonID,UserID,SessionDate,PagesRead,StartPage,EndPage,
                        Notes,DurationSeconds,StartedAt,EndedAt)
                       VALUES(?,NULL,?,?,?,?,?,?,?,?,?)""",
                    (book_id, self.user["UserID"], ended.strftime("%Y-%m-%d"),
                     pages, start_page, end_page or None, self.notes.toPlainText().strip() or None,
                     self.elapsed, self.started_at.isoformat(timespec="seconds"),
                     ended.isoformat(timespec="seconds"))
                )
                c.execute(
                    """INSERT INTO UserBookProgress(UserID,BookID,Status,StartedAt)
                       VALUES(?,?,'reading',?)
                       ON CONFLICT(UserID,BookID) DO NOTHING""",
                    (self.user["UserID"], book_id, self.started_at.strftime("%Y-%m-%d"))
                )
            QMessageBox.information(self, "جلسه ثبت شد",
                                    "زمان فعال مطالعه: %s\nصفحات ثبت‌شده: %d" %
                                    (fmt_duration(self.elapsed), pages))
        except Exception as exc:
            QMessageBox.critical(self, "خطا در ثبت مطالعه", str(exc))
            return
        self.reset_timer()
        self.refresh_history()
        self.status.setText("جلسه مطالعه با موفقیت ذخیره شد.")

    def reset_timer(self):
        self.elapsed = 0
        self.started_at = None
        self.running = False
        self.clock.setText("۰۰:۰۰:۰۰")
        self.start_button.setEnabled(True)
        self.pause_button.setEnabled(False)
        self.pause_button.setText("مکث")
        self.finish_button.setEnabled(False)
        self.book.setEnabled(True)
        self.notes.clear()

    def complete_book(self):
        book_id = self.book.currentData()
        if book_id is None:
            return
        if self.running or self.started_at:
            QMessageBox.warning(self, "زمان‌سنج فعال", "ابتدا جلسه مطالعه را پایان دهید و ذخیره کنید.")
            return
        with self.db.session() as c:
            c.execute("UPDATE BookSelections SET Status='completed' WHERE UserID=? AND BookID=? AND Status='selected'",
                      (self.user["UserID"], book_id))
            c.execute(
                """INSERT INTO UserBookProgress(UserID,BookID,Status,StartedAt,CompletedAt)
                   VALUES(?,?,'completed',?,?)
                   ON CONFLICT(UserID,BookID) DO UPDATE SET Status='completed',
                   CompletedAt=excluded.CompletedAt""",
                (self.user["UserID"], book_id, date.today().isoformat(), datetime.now().isoformat(timespec="seconds"))
            )
            row = c.execute("SELECT Title FROM Books WHERE BookID=?", (book_id,)).fetchone()
        QMessageBox.information(self, "کتاب تمام شد",
                                "کتاب «%s» به فهرست کتاب‌های تمام‌شده شما اضافه شد." % row["Title"])
        self.take_quiz()

    def import_text(self):
        book_id = self.book.currentData()
        if book_id is None:
            QMessageBox.information(self, "انتخاب کتاب", "ابتدا کتابی را انتخاب کنید.")
            return
        path, _ = QFileDialog.getOpenFileName(
            self, "انتخاب فایل متن کتاب", "",
            "فایل‌های کتاب (*.pdf *.epub *.txt);;همه فایل‌ها (*.*)"
        )
        if not path:
            return
        try:
            count, target = import_book_text(self.db, book_id, path)
            QMessageBox.information(self, "متن کتاب ذخیره شد",
                                    "متن کتاب استخراج و برای استفاده در آزمون ذخیره شد.\nتعداد نویسه‌ها: %s" % format(count, ","))
        except Exception as exc:
            QMessageBox.critical(self, "خطا در واردکردن متن", str(exc))

    def generate_questions(self):
        book_id = self.book.currentData()
        if book_id is None:
            return
        try:
            count = generate_text_quiz(self.db, book_id)
            QMessageBox.information(
                self, "آزمون ساخته شد",
                "%d سؤال چهارگزینه‌ای از متن واردشده ساخته شد.\n"
                "این نسخه سؤال‌های جای‌خالی و بازیابی واژه را به‌صورت آفلاین تولید می‌کند؛ برای آزمون مفهومی، سؤال‌های دستی را ثبت کنید." % count
            )
        except Exception as exc:
            QMessageBox.warning(self, "ساخت آزمون", str(exc))

    def view_text(self):
        book_id = self.book.currentData()
        if book_id is None:
            return
        with self.db.session() as c:
            row = c.execute("SELECT TextContent,CharacterCount,SourceFormat FROM BookTexts WHERE BookID=?", (book_id,)).fetchone()
        if not row:
            QMessageBox.information(self, "متن کتاب", "برای این کتاب هنوز فایلی وارد نشده است.")
            return
        dialog = QDialog(self)
        dialog.setWindowTitle("متن استخراج‌شده کتاب")
        dialog.resize(850, 650)
        dialog.setLayoutDirection(Qt.RightToLeft)
        layout = QVBoxLayout(dialog)
        info = QLabel("قالب: %s | تعداد نویسه: %s" % (row["SourceFormat"], format(row["CharacterCount"], ",")))
        layout.addWidget(info)
        view = QTextEdit()
        view.setReadOnly(True)
        view.setPlainText(row["TextContent"])
        layout.addWidget(view, 1)
        close = QPushButton("بستن")
        close.clicked.connect(dialog.accept)
        layout.addWidget(close)
        dialog.exec_()

    def take_quiz(self):
        book_id = self.book.currentData()
        if book_id is None:
            return
        with self.db.session() as c:
            progress = c.execute(
                "SELECT Status FROM UserBookProgress WHERE UserID=? AND BookID=?",
                (self.user["UserID"], book_id)
            ).fetchone()
            row = c.execute("SELECT Title FROM Books WHERE BookID=?", (book_id,)).fetchone()
            count = c.execute(
                "SELECT COUNT(*) FROM QuizQuestions WHERE BookID=? AND IsActive=1",
                (book_id,)
            ).fetchone()[0]
        if not progress or progress["Status"] != "completed":
            QMessageBox.information(self, "پایان مطالعه", "برای شرکت در آزمون، ابتدا گزینه «اتمام مطالعه این کتاب» را ثبت کنید.")
            return
        if count < 10:
            with self.db.session() as c:
                has_text = c.execute(
                    "SELECT 1 FROM BookTexts WHERE BookID=?", (book_id,)
                ).fetchone()
            if has_text:
                try:
                    generate_text_quiz(self.db, book_id)
                    count = 10
                except Exception as exc:
                    QMessageBox.warning(self, "ساخت آزمون", str(exc))
                    return
            else:
                QMessageBox.information(
                    self, "آزمون آماده نیست",
                    "برای این کتاب هنوز ۱۰ سؤال فعال ثبت نشده و متن کتاب هم وارد نشده است.\n"
                    "ابتدا فایل PDF، EPUB یا TXT را وارد کنید تا آزمون ساده خودکار ساخته شود، "
                    "یا ۱۰ سؤال را دستی ثبت کنید."
                )
                return
        dialog = QuizDialog(self.db, self.user, book_id, row["Title"], self)
        if dialog.exec_() == QDialog.Accepted:
            self.status.setText("آزمون ثبت شد. برای دیدن امتیاز به بخش آمار و رتبه‌بندی بروید.")

    def add_questions(self):
        dialog = QuestionEntryDialog(self.db, self)
        if dialog.exec_() == QDialog.Accepted:
            QMessageBox.information(self, "آزمون", "۱۰ سؤال کتاب ذخیره شد؛ اکنون آزمون آماده است.")

    def refresh_history(self):
        with self.db.session() as c:
            rows = c.execute(
                """SELECT b.Title,r.SessionDate,r.PagesRead,r.DurationSeconds
                   FROM ReadingSessions r JOIN Books b ON b.BookID=r.BookID
                   WHERE r.UserID=?
                     AND NOT EXISTS (SELECT 1 FROM StudyExclusions x
                                     WHERE x.UserID=r.UserID AND x.BookID=r.BookID)
                   ORDER BY r.SessionID DESC LIMIT 20""",
                (self.user["UserID"],)
            ).fetchall()
        self.history.setRowCount(len(rows))
        for i, row in enumerate(rows):
            seconds = int(row["DurationSeconds"] or 0)
            speed = (row["PagesRead"] / (seconds / 3600.0)) if seconds > 0 else 0
            values = [row["Title"], row["SessionDate"], row["PagesRead"],
                      fmt_duration(seconds), "%.1f" % speed]
            for j, value in enumerate(values):
                self.history.setItem(i, j, QTableWidgetItem(str(value)))

    def refresh(self):
        self.refresh_books()
        self.refresh_history()


class BookRoulettePage(QWidget):
    def __init__(self, db, user):
        super().__init__()
        self.db, self.user = db, user
        self.current_book = None
        self.setLayoutDirection(Qt.RightToLeft)
        root = QVBoxLayout(self)
        title = QLabel("قرعه‌کشی کتاب")
        title.setObjectName("pageTitle")
        root.addWidget(title)
        intro = QLabel("از میان کتاب‌های موجود و کتاب‌هایی که قبلاً برای مطالعه انتخاب نکرده‌اید، یک کتاب به‌صورت تصادفی انتخاب کنید.")
        intro.setWordWrap(True)
        root.addWidget(intro)
        self.book_title = QLabel("برای شروع، دکمه انتخاب تصادفی را بزنید.")
        self.book_title.setAlignment(Qt.AlignCenter)
        self.book_title.setWordWrap(True)
        self.book_title.setStyleSheet("font-size:22pt;font-weight:bold;color:#f0cf7a;background:#173b58;border-radius:12px;padding:28px;")
        root.addWidget(self.book_title, 1)
        self.details = QLabel("")
        self.details.setWordWrap(True)
        self.details.setAlignment(Qt.AlignCenter)
        root.addWidget(self.details)
        buttons = QHBoxLayout()
        self.draw_button = QPushButton("انتخاب تصادفی کتاب")
        self.accept_button = QPushButton("قبول؛ اضافه به فهرست مطالعه")
        self.reject_button = QPushButton("رد کردن")
        self.accept_button.setEnabled(False)
        self.reject_button.setEnabled(False)
        self.draw_button.clicked.connect(self.draw)
        self.accept_button.clicked.connect(self.accept_book)
        self.reject_button.clicked.connect(self.reject_book)
        buttons.addWidget(self.draw_button)
        buttons.addWidget(self.accept_button)
        buttons.addWidget(self.reject_button)
        root.addLayout(buttons)
        self.status = QLabel("کتاب‌های امانت‌رفته در قرعه‌کشی شرکت داده نمی‌شوند.")
        self.status.setWordWrap(True)
        root.addWidget(self.status)
        list_title = QLabel("فهرست کتاب‌های انتخاب‌شده من")
        list_title.setObjectName("pageTitle")
        root.addWidget(list_title)
        selection_actions = QHBoxLayout()
        remove_selection = QPushButton("حذف کتاب انتخاب‌شده از فهرست")
        remove_selection.clicked.connect(self.remove_selection)
        selection_actions.addWidget(remove_selection)
        selection_actions.addStretch(1)
        root.addLayout(selection_actions)
        self.selected_grid = QTableWidget(0, 4)
        self.selected_grid.setHorizontalHeaderLabels(["شناسه", "عنوان کتاب", "تاریخ انتخاب", "وضعیت"])
        self.selected_grid.setColumnHidden(0, True)
        self.selected_grid.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.selected_grid.setSelectionBehavior(QTableWidget.SelectRows)
        self.selected_grid.setSelectionMode(QTableWidget.SingleSelection)
        self.selected_grid.setEditTriggers(QTableWidget.NoEditTriggers)
        self.selected_grid.setMaximumHeight(190)
        root.addWidget(self.selected_grid)
        self.refresh_selections()

    def refresh_selections(self):
        with self.db.session() as c:
            rows = c.execute(
                """SELECT s.BookID,b.Title,s.SelectedAt,s.Status FROM BookSelections s
                   JOIN Books b ON b.BookID=s.BookID WHERE s.UserID=?
                   AND s.Status IN ('selected','completed') ORDER BY s.SelectedAt DESC""",
                (self.user["UserID"],)
            ).fetchall()
        self.selected_grid.setRowCount(len(rows))
        for i, row in enumerate(rows):
            status = "تمام‌شده" if row["Status"] == "completed" else "در فهرست مطالعه"
            values = [row["BookID"], row["Title"], row["SelectedAt"], status]
            for j, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                if j == 0: item.setData(Qt.UserRole, row["BookID"])
                self.selected_grid.setItem(i, j, item)

    def remove_selection(self):
        row = self.selected_grid.currentRow()
        if row < 0:
            QMessageBox.information(self, "انتخاب کتاب", "ابتدا کتاب موردنظر را از فهرست انتخاب کنید.")
            return
        book_id = self.selected_grid.item(row, 0).data(Qt.UserRole)
        if self.selected_grid.item(row, 3).text() == "تمام‌شده":
            QMessageBox.information(self, "کتاب تمام‌شده", "کتاب‌های تمام‌شده از سوابق مطالعه و امتیاز شما حذف نمی‌شوند.")
            return
        if QMessageBox.question(self, "تأیید حذف", "این کتاب از فهرست مطالعه شما حذف شود؟",
                                QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
            return
        with self.db.session() as c:
            c.execute("UPDATE BookSelections SET Status='rejected' WHERE UserID=? AND BookID=? AND Status='selected'",
                      (self.user["UserID"], book_id))
        self.refresh_selections()

    def draw(self):
        with self.db.session() as c:
            row = c.execute(
                """SELECT b.BookID,b.Title,b.PageCount,b.PublicationYear,
                          COALESCE(p.PublisherName,'') AS Publisher,
                          COALESCE((SELECT group_concat(a.FullName, '، ')
                            FROM BookAuthors ba JOIN Authors a ON a.AuthorID=ba.AuthorID
                            WHERE ba.BookID=b.BookID AND ba.Role='author'),'') AS Authors
                   FROM Books b LEFT JOIN Publishers p ON p.PublisherID=b.PublisherID
                   WHERE b.Status<>'loaned'
                     AND NOT EXISTS(SELECT 1 FROM Loans l
                                    WHERE l.BookID=b.BookID AND l.ReturnDate IS NULL)
                     AND NOT EXISTS(SELECT 1 FROM BookSelections s
                                    WHERE s.UserID=? AND s.BookID=b.BookID
                                      AND s.Status IN ('selected','completed'))
                     AND NOT EXISTS(SELECT 1 FROM UserBookProgress p
                                    WHERE p.UserID=? AND p.BookID=b.BookID
                                      AND p.Status='completed')
                     AND NOT EXISTS(SELECT 1 FROM StudyExclusions x
                                    WHERE x.UserID=? AND x.BookID=b.BookID)
                   ORDER BY RANDOM() LIMIT 1""",
                (self.user["UserID"], self.user["UserID"], self.user["UserID"])
            ).fetchone()
        if not row:
            self.current_book = None
            self.book_title.setText("کتاب واجد شرایطی برای انتخاب باقی نمانده است.")
            self.details.setText("کتاب‌های انتخاب‌شده قبلی تا زمانی که انتخاب شما لغو نشود، دوباره وارد قرعه‌کشی نمی‌شوند.")
            self.accept_button.setEnabled(False)
            self.reject_button.setEnabled(False)
            return
        self.current_book = dict(row)
        self.book_title.setText(row["Title"])
        info = []
        if row["Authors"]:
            info.append("نویسنده: " + row["Authors"])
        if row["Publisher"]:
            info.append("ناشر: " + row["Publisher"])
        if row["PageCount"]:
            info.append("تعداد صفحات: " + str(row["PageCount"]))
        if row["PublicationYear"]:
            info.append("سال انتشار: " + str(row["PublicationYear"]))
        self.details.setText(" | ".join(info))
        self.accept_button.setEnabled(True)
        self.reject_button.setEnabled(True)
        self.status.setText("اگر قبول کنید، این کتاب از قرعه‌کشی‌های بعدی همین حساب حذف می‌شود.")

    def accept_book(self):
        if not self.current_book:
            return
        with self.db.session() as c:
            c.execute(
                """INSERT INTO BookSelections(UserID,BookID,Status)
                   VALUES(?,?,'selected')
                   ON CONFLICT(UserID,BookID) DO UPDATE SET
                   Status='selected',SelectedAt=CURRENT_TIMESTAMP""",
                (self.user["UserID"], self.current_book["BookID"])
            )
        title = self.current_book["Title"]
        self.current_book = None
        self.book_title.setText("کتاب «%s» به فهرست انتخاب‌های شما اضافه شد." % title)
        self.details.setText("این کتاب دیگر در قرعه‌کشی‌های بعدی شما نمایش داده نمی‌شود.")
        self.accept_button.setEnabled(False)
        self.reject_button.setEnabled(False)
        self.refresh_selections()

    def reject_book(self):
        if not self.current_book:
            return
        with self.db.session() as c:
            c.execute(
                """INSERT INTO BookSelections(UserID,BookID,Status)
                   VALUES(?,?,'rejected')
                   ON CONFLICT(UserID,BookID) DO UPDATE SET
                   Status='rejected',SelectedAt=CURRENT_TIMESTAMP""",
                (self.user["UserID"], self.current_book["BookID"])
            )
        self.current_book = None
        self.book_title.setText("این پیشنهاد رد شد.")
        self.details.setText("کتاب ردشده می‌تواند در قرعه‌کشی بعدی دوباره انتخاب شود.")
        self.accept_button.setEnabled(False)
        self.reject_button.setEnabled(False)

    def refresh(self):
        self.refresh_selections()


class StatisticsPage(QWidget):
    def __init__(self, db, user):
        super().__init__()
        self.db, self.user = db, user
        self.setLayoutDirection(Qt.RightToLeft)
        root = QVBoxLayout(self)
        title = QLabel("آمار مطالعه و رتبه‌بندی کاربران")
        title.setObjectName("pageTitle")
        root.addWidget(title)
        self.score = QLabel("۰ از ۱۰۰")
        self.score.setAlignment(Qt.AlignCenter)
        self.score.setStyleSheet("font-size:28pt;font-weight:bold;color:#d6b56d;background:#173b58;border-radius:12px;padding:12px;")
        root.addWidget(self.score)
        self.metrics = QLabel()
        self.metrics.setWordWrap(True)
        self.metrics.setStyleSheet("font-size:11pt;color:#f4f1e9;background:#203b54;border-radius:8px;padding:12px;")
        root.addWidget(self.metrics)
        scoring = QLabel("فرمول امتیاز: آزمون‌ها ۳۵٪ | زمان و استمرار مطالعه ۲۵٪ | سرعت مطالعه ۱۵٪ | کتاب‌های تمام‌شده ۲۵٪. برای جلوگیری از تکرارپذیری، فقط نخستین آزمون هر کتاب در رتبه‌بندی محاسبه می‌شود.")
        scoring.setWordWrap(True)
        scoring.setStyleSheet("color:#e2d6b7;padding:6px;")
        root.addWidget(scoring)
        self.chart = BarChart()
        root.addWidget(self.chart)
        root.addWidget(QLabel("رتبه‌بندی همه کاربران"))
        self.leaderboard = QTableWidget(0, 4)
        self.leaderboard.setHorizontalHeaderLabels(["رتبه", "کاربر", "امتیاز", "کتاب تمام‌شده"])
        self.leaderboard.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.leaderboard.setEditTriggers(QTableWidget.NoEditTriggers)
        self.leaderboard.setMaximumHeight(240)
        root.addWidget(self.leaderboard)
        refresh = QPushButton("به‌روزرسانی آمار")
        refresh.clicked.connect(self.refresh)
        root.addWidget(refresh)
        root.addStretch(1)
        self.refresh()

    def refresh(self):
        metrics = user_metrics(self.db, self.user["UserID"])
        self.score.setText("%.1f / ۱۰۰ امتیاز" % metrics["score"])
        self.metrics.setText(
            "زمان مطالعه فعال: %s ساعت\n"
            "صفحات خوانده‌شده: %d\n"
            "سرعت متوسط: %.1f صفحه در ساعت\n"
            "کتاب‌های تمام‌شده: %d\n"
            "روزهای مطالعه در ۳۰ روز اخیر: %d\n"
            "میانگین آزمون نخست: %.1f از ۱۰۰\n"
            "امتیازها: آزمون %.1f/۳۵ | زمان و استمرار %.1f/۲۵ | سرعت %.1f/۱۵ | کتاب‌ها %.1f/۲۵\n"
            "جلسات مطالعه: %d"
            % (round(metrics["seconds"] / 3600.0, 1), metrics["pages"],
               metrics["speed"], metrics["completed"], metrics["active_days"],
               metrics["quiz_avg"], metrics["quiz_points"],
               metrics["duration_points"] + metrics["consistency_points"],
               metrics["speed_points"], metrics["books_points"], metrics["sessions"])
        )
        today = date.today()
        start = today - timedelta(days=6)
        values = []
        with self.db.session() as c:
            rows = c.execute(
                """SELECT SessionDate,COALESCE(SUM(DurationSeconds),0) AS seconds
                   FROM ReadingSessions WHERE UserID=? AND SessionDate>=?
                   GROUP BY SessionDate""",
                (self.user["UserID"], start.isoformat())
            ).fetchall()
            by_day = {r["SessionDate"]: int(r["seconds"] or 0) // 60 for r in rows}
        for offset in range(7):
            day = start + timedelta(days=offset)
            values.append((day.strftime("%m/%d"), by_day.get(day.isoformat(), 0)))
        self.chart.set_values(values)
        with self.db.session() as c:
            users = c.execute("SELECT UserID,DisplayName FROM Users WHERE IsActive=1").fetchall()
        ranking = []
        for item in users:
            m = user_metrics(self.db, item["UserID"])
            ranking.append((item["DisplayName"], m["score"], m["completed"]))
        ranking.sort(key=lambda x: (-x[1], x[0]))
        self.leaderboard.setRowCount(len(ranking))
        for index, row in enumerate(ranking):
            values = [index + 1, row[0], "%.1f" % row[1], row[2]]
            for col, value in enumerate(values):
                self.leaderboard.setItem(index, col, QTableWidgetItem(str(value)))
