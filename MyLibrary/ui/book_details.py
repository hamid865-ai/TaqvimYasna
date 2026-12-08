# -*- coding: utf-8 -*-
"""Read-only book details and Persian online text-to-speech dialog."""
import hashlib
from pathlib import Path
from PyQt5.QtCore import Qt, QUrl, QThread, pyqtSignal
from PyQt5.QtGui import QPixmap
from PyQt5.QtNetwork import QNetworkAccessManager, QNetworkRequest
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QTextBrowser,
    QPushButton, QMessageBox, QComboBox
)
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent


class SpeechWorker(QThread):
    ready = pyqtSignal(str)
    failed = pyqtSignal(str)

    def __init__(self, text, output_path, parent=None):
        super().__init__(parent)
        self.text = text
        self.output_path = output_path

    def run(self):
        try:
            from gtts import gTTS
            gTTS(text=self.text, lang="fa", slow=False, timeout=10).save(str(self.output_path))
            self.ready.emit(str(self.output_path))
        except Exception as exc:
            self.failed.emit(str(exc))


class BookDetailsDialog(QDialog):
    def __init__(self, book, authors, publisher, cache_dir, speech_text=None, parent=None):
        super().__init__(parent)
        self.book = book
        self.speech_text = (speech_text or book.get('Description') or '').strip()
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.worker = None
        self.player = QMediaPlayer(self)
        self.setWindowTitle("مشخصات کتاب")
        self.setMinimumSize(760, 560)
        self.resize(900, 650)
        self.setLayoutDirection(Qt.RightToLeft)

        root = QVBoxLayout(self)
        top = QHBoxLayout()
        self.cover = QLabel()
        self.cover.setFixedSize(220, 310)
        self.cover.setAlignment(Qt.AlignCenter)
        self.cover.setStyleSheet("background:#e8e4dc;border:1px solid #c8bda8;border-radius:8px;")
        cover_value = str(book.get("CoverPath") or "").strip()
        has_cover = False
        if cover_value.lower().startswith(("http://", "https://")):
            self.cover.setText("در حال دریافت تصویر جلد...")
            self.cover_network = QNetworkAccessManager(self)
            self.cover_network.finished.connect(self._cover_downloaded)
            self.cover_network.get(QNetworkRequest(QUrl(cover_value)))
            has_cover = True
        else:
            cover_path = Path(cover_value)
            if cover_path.is_file():
                pix = QPixmap(str(cover_path))
                if not pix.isNull():
                    self.cover.setPixmap(pix.scaled(self.cover.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))
                    has_cover = True
        if not has_cover:
            self.cover.setText("تصویر جلد ثبت نشده است")
        top.addWidget(self.cover)

        meta = QVBoxLayout()
        title = QLabel(book.get("Title") or "بدون عنوان")
        title.setWordWrap(True)
        title.setStyleSheet("font-size:18pt;font-weight:bold;color:#D6B56D;")
        meta.addWidget(title)
        lines = [
            ("نویسنده / مترجم", authors or "ثبت نشده"),
            ("ناشر", publisher or "ثبت نشده"),
            ("سال انتشار", book.get("PublicationYear")),
            ("نوبت چاپ", book.get("Edition")),
            ("تعداد صفحات", book.get("PageCount")),
            ("شابک", book.get("ISBN")),
            ("زبان", book.get("Language")),
            ("وضعیت", "امانت‌رفته" if book.get("Status") == "loaned" else "موجود"),
        ]
        for label, value in lines:
            if value not in (None, ""):
                item = QLabel("<b>%s:</b> %s" % (label, value))
                item.setWordWrap(True)
                meta.addWidget(item)
        meta.addStretch(1)
        top.addLayout(meta, 1)
        root.addLayout(top)

        summary_title = QLabel("خلاصه و توضیحات کتاب")
        summary_title.setStyleSheet("font-weight:bold;font-size:12pt;")
        root.addWidget(summary_title)
        self.summary = QTextBrowser()
        self.summary.setOpenExternalLinks(False)
        self.summary.setPlainText(book.get("Description") or "برای این کتاب هنوز خلاصه‌ای ثبت نشده است.")
        root.addWidget(self.summary, 1)

        controls = QHBoxLayout()
        self.play_button = QPushButton("خواندن متن")
        self.pause_button = QPushButton("مکث")
        self.stop_button = QPushButton("توقف")
        self.speed = QComboBox()
        for caption, rate in [("آهسته", 0.8), ("عادی", 1.0), ("تند", 1.2), ("خیلی تند", 1.5)]:
            self.speed.addItem(caption, rate)
        self.speed.setCurrentIndex(1)
        self.play_button.clicked.connect(self.play_text)
        self.pause_button.clicked.connect(self.pause_text)
        self.stop_button.clicked.connect(self.stop_text)
        self.speed.currentIndexChanged.connect(self.change_speed)
        controls.addWidget(self.play_button)
        controls.addWidget(self.pause_button)
        controls.addWidget(self.stop_button)
        controls.addWidget(QLabel("سرعت:"))
        controls.addWidget(self.speed)
        controls.addStretch(1)
        close = QPushButton("بستن")
        close.clicked.connect(self.accept)
        controls.addWidget(close)
        root.addLayout(controls)
        self.player.stateChanged.connect(self._player_state)

    def _cover_downloaded(self, reply):
        try:
            if reply.error():
                self.cover.setText("دریافت جلد ممکن نشد")
                return
            pix = QPixmap()
            if pix.loadFromData(bytes(reply.readAll())):
                self.cover.setPixmap(pix.scaled(
                    self.cover.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
                ))
            else:
                self.cover.setText("تصویر جلد معتبر نیست")
        finally:
            reply.deleteLater()

    def _speech_text(self):
        return self.speech_text

    def _cache_path(self):
        key = hashlib.sha1((str(self.book.get("BookID")) + self._speech_text()).encode("utf-8")).hexdigest()
        return self.cache_dir / (key + ".mp3")

    def play_text(self):
        text = self._speech_text()
        if not text:
            QMessageBox.information(self, "متن موجود نیست", "ابتدا خلاصه یا توضیحات کتاب را ثبت کنید.")
            return
        path = self._cache_path()
        if path.is_file():
            self._start_audio(path)
            return
        if self.worker is not None and self.worker.isRunning():
            return
        self.play_button.setEnabled(False)
        self.play_button.setText("در حال آماده‌سازی صدا...")
        self.worker = SpeechWorker(text, path, self)
        self.worker.ready.connect(self._speech_ready)
        self.worker.failed.connect(self._speech_failed)
        self.worker.start()

    def _speech_ready(self, path):
        self.play_button.setEnabled(True)
        self.play_button.setText("خواندن متن")
        self._start_audio(Path(path))

    def _speech_failed(self, error):
        self.play_button.setEnabled(True)
        self.play_button.setText("تلاش دوباره")
        QMessageBox.warning(self, "تولید گفتار ناموفق بود",
                            "برای ساخت صدای فارسی به اینترنت نیاز است. اتصال اینترنت را بررسی کنید.\n\n" + error)

    def _start_audio(self, path):
        self.player.setMedia(QMediaContent(QUrl.fromLocalFile(str(path.resolve()))))
        self.player.setPlaybackRate(float(self.speed.currentData()))
        self.player.play()

    def pause_text(self):
        if self.player.state() == QMediaPlayer.PlayingState:
            self.player.pause()
        elif self.player.state() == QMediaPlayer.PausedState:
            self.player.play()

    def stop_text(self):
        self.player.stop()

    def change_speed(self, index):
        self.player.setPlaybackRate(float(self.speed.itemData(index)))

    def _player_state(self, state):
        if state == QMediaPlayer.PlayingState:
            self.pause_button.setText("مکث")
        elif state == QMediaPlayer.PausedState:
            self.pause_button.setText("ادامه")
        else:
            self.pause_button.setText("مکث")

    def closeEvent(self, event):
        self.player.stop()
        if self.worker is not None and self.worker.isRunning():
            self.worker.wait()
        event.accept()
