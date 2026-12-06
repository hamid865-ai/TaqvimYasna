
from datetime import datetime

from PyQt5.QtCore import Qt, QTimer, QPointF
from PyQt5.QtGui import (
    QPixmap, QPainter, QPen, QBrush, QColor, QFont
)
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QGridLayout, QSizePolicy
)

from config import BACKGROUND_PATH
from modules.music_player import MusicPlayer
from modules.quote_manager import QuoteManager


# --------------------------------------------------
# تبدیل اعداد انگلیسی به فارسی
# --------------------------------------------------

def to_persian_digits(value):
    table = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
    return str(value).translate(table)


def gregorian_to_jalali(gy, gm, gd):
    g_days = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    gy2 = gy - 1600
    days = (365 * gy2 + (gy2 + 3) // 4 - (gy2 + 99) // 100
            + (gy2 + 399) // 400 + gd + g_days[gm - 1])
    if gm > 2 and ((gy % 4 == 0 and gy % 100 != 0) or gy % 400 == 0):
        days += 1
    days -= 79
    jy = 979 + 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        jm = 1 + days // 31
        jd = 1 + days % 31
    else:
        jm = 7 + (days - 186) // 30
        jd = 1 + (days - 186) % 30
    return jy, jm, jd


# --------------------------------------------------
# ساعت عقربه ای
# --------------------------------------------------

class AnalogClock(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setMinimumSize(125, 125)
        self.setMaximumSize(175, 175)

    def paintEvent(self, event):

        side = min(self.width(), self.height())

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        painter.translate(
            self.width() / 2,
            self.height() / 2
        )

        painter.scale(side / 200.0, side / 200.0)

        # صفحه ساعت
        painter.setBrush(QColor("#08243D"))
        painter.setPen(
            QPen(QColor("#DDB65F"), 5)
        )

        painter.drawEllipse(
            QPointF(0, 0), 96, 96
        )

        now = datetime.now()

        # خطوط دقیقه ها
        for i in range(60):

            painter.save()
            painter.rotate(i * 6)

            if i % 5 == 0:
                painter.setPen(
                    QPen(QColor("#E8C56F"), 3)
                )
                painter.drawLine(0, -82, 0, -91)
            else:
                painter.setPen(
                    QPen(QColor("#A9B6C2"), 1)
                )
                painter.drawLine(0, -87, 0, -91)

            painter.restore()

        # اعداد ساعت
        painter.setPen(QColor("#F2D58E"))
        painter.setFont(QFont("Tahoma", 12, QFont.Bold))

        for number in range(1, 13):

            angle = number * 30

            painter.save()
            painter.rotate(angle)

            painter.drawText(
                -12, -62, 24, 24,
                Qt.AlignCenter,
                to_persian_digits(number)
            )

            painter.restore()

        # محاسبه زاویه عقربه ها
        second = now.second
        minute = now.minute + second / 60.0
        hour = (now.hour % 12) + minute / 60.0

        # عقربه ساعت
        painter.save()
        painter.rotate(hour * 30)

        painter.setPen(
            QPen(QColor("#F0D18A"), 7,
                 Qt.SolidLine, Qt.RoundCap)
        )
        painter.drawLine(0, 8, 0, -48)
        painter.restore()

        # عقربه دقیقه
        painter.save()
        painter.rotate(minute * 6)

        painter.setPen(
            QPen(QColor("#DDB65F"), 4,
                 Qt.SolidLine, Qt.RoundCap)
        )
        painter.drawLine(0, 10, 0, -70)
        painter.restore()

        # عقربه ثانیه
        painter.save()
        painter.rotate(second * 6)

        painter.setPen(
            QPen(QColor("#E7B84F"), 1.5,
                 Qt.SolidLine, Qt.RoundCap)
        )
        painter.drawLine(0, 15, 0, -78)
        painter.restore()

        # مرکز ساعت
        painter.setBrush(QColor("#E6BD63"))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(
            QPointF(0, 0), 6, 6
        )

        painter.end()


# --------------------------------------------------
# کارت آماری
# --------------------------------------------------

class StatCard(QFrame):

    def __init__(self, title, icon, value="۰", parent=None):
        super().__init__(parent)

        self.setObjectName("statCard")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 12, 8, 12)
        layout.setSpacing(5)

        icon_label = QLabel(icon)
        icon_label.setObjectName("statIcon")
        icon_label.setAlignment(Qt.AlignCenter)

        self.value_label = QLabel(str(value))
        self.value_label.setObjectName("statValue")
        self.value_label.setAlignment(Qt.AlignCenter)

        title_label = QLabel(title)
        title_label.setObjectName("statTitle")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setWordWrap(True)

        layout.addWidget(icon_label)
        layout.addWidget(self.value_label)
        layout.addWidget(title_label)


# --------------------------------------------------
# داشبورد اصلی
# --------------------------------------------------

class Dashboard(QWidget):

    def __init__(self, database, parent=None):
        super().__init__(parent)

        self.db = database

        self.quote_manager = QuoteManager(database)

        self.background_pixmap = QPixmap(
            str(BACKGROUND_PATH)
        )

        self._build_ui()

        self.refresh_stats()

        # به روزرسانی ساعت
        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(
            self.update_clock
        )
        self.clock_timer.start(1000)

        self.update_clock()

    # --------------------------------------------------
    # پس زمینه
    # --------------------------------------------------

    def paintEvent(self, event):

        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.SmoothPixmapTransform
        )

        if not self.background_pixmap.isNull():

            scaled = self.background_pixmap.scaled(
                self.size(),
                Qt.KeepAspectRatioByExpanding,
                Qt.SmoothTransformation
            )

            x = (scaled.width() - self.width()) // 2
            y = (scaled.height() - self.height()) // 2

            painter.drawPixmap(-x, -y, scaled)

        else:

            painter.fillRect(
                self.rect(),
                QColor("#071D33")
            )

        painter.end()

    # --------------------------------------------------
    # ساخت رابط کاربری
    # --------------------------------------------------

    def _build_ui(self):

        self.setObjectName("dashboard")

        root = QVBoxLayout(self)

        root.setContentsMargins(20, 15, 20, 14)
        root.setSpacing(12)

        # ----------------------------------------------
        # بخش بالایی: ساعت و عنوان
        # ----------------------------------------------

        header = QHBoxLayout()
        header.setSpacing(12)

        # ساعت عقربه ای
        self.analog_clock = AnalogClock()
        header.addWidget(
            self.analog_clock,
            0,
            Qt.AlignLeft | Qt.AlignVCenter
        )

        # تاریخ و ساعت دیجیتال
        date_panel = QFrame()
        date_panel.setObjectName("datePanel")

        date_layout = QVBoxLayout(date_panel)
        date_layout.setContentsMargins(12, 12, 12, 12)

        self.day_label = QLabel()
        self.day_label.setObjectName("dateText")
        self.day_label.setAlignment(Qt.AlignCenter)

        self.time_label = QLabel()
        self.time_label.setObjectName("digitalTime")
        self.time_label.setAlignment(Qt.AlignCenter)

        date_layout.addWidget(self.day_label)
        date_layout.addStretch(1)
        date_layout.addWidget(self.time_label)

        header.addWidget(date_panel, 1)

        # عنوان کتابخانه
        title_box = QVBoxLayout()

        title = QLabel("کتابخانه شخصی من")
        title.setObjectName("welcomeTitle")
        title.setAlignment(Qt.AlignCenter)

        subtitle = QLabel("My Home Library")
        subtitle.setObjectName("brandLabel")
        subtitle.setAlignment(Qt.AlignCenter)

        motto = QLabel(
            "کتاب، دوست همیشگی انسان است..."
        )
        motto.setObjectName("welcomeSubtitle")
        motto.setAlignment(Qt.AlignCenter)

        title_box.addStretch(1)
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        title_box.addWidget(motto)
        title_box.addStretch(1)

        header.addLayout(title_box, 2)

        root.addLayout(header)

        # ----------------------------------------------
        # کارت های آماری
        # ----------------------------------------------

        stats = QGridLayout()
        stats.setSpacing(10)

        self.book_card = StatCard(
            "کل کتاب‌ها", "▤"
        )

        self.loan_card = StatCard(
            "امانت‌های فعال", "🤝"
        )

        self.reading_card = StatCard(
            "کتاب‌های در حال مطالعه", "♟"
        )

        self.people_card = StatCard(
            "اشخاص ثبت‌شده", "●"
        )

        cards = [
            self.book_card,
            self.loan_card,
            self.reading_card,
            self.people_card
        ]

        for i, card in enumerate(cards):
            stats.addWidget(card, 0, i)

        root.addLayout(stats)

        # ----------------------------------------------
        # سخن روز
        # ----------------------------------------------

        quote_frame = QFrame()
        quote_frame.setObjectName("quoteCard")

        quote_layout = QVBoxLayout(quote_frame)
        quote_layout.setContentsMargins(
            20, 12, 20, 12
        )

        quote_heading = QLabel("✦  سخن روز  ✦")
        quote_heading.setObjectName("sectionHeading")
        quote_heading.setAlignment(Qt.AlignRight)

        quote_text, quote_author = (
            self.quote_manager.get_today_quote()
        )

        self.quote_label = QLabel(quote_text)
        self.quote_label.setObjectName("quoteText")
        self.quote_label.setWordWrap(True)
        self.quote_label.setAlignment(Qt.AlignCenter)

        self.quote_author_label = QLabel(quote_author)
        self.quote_author_label.setObjectName("quoteAuthor")
        self.quote_author_label.setAlignment(Qt.AlignCenter)

        quote_layout.addWidget(quote_heading)
        quote_layout.addStretch(1)
        quote_layout.addWidget(self.quote_label)
        quote_layout.addWidget(self.quote_author_label)
        quote_layout.addStretch(1)

        root.addWidget(quote_frame, 1)

        # ----------------------------------------------
        # پخش کننده موسیقی
        # ----------------------------------------------

        music_heading = QLabel(
            "♫  موسیقی کتابخانه"
        )

        music_heading.setObjectName("sectionHeading")
        music_heading.setAlignment(Qt.AlignRight)

        root.addWidget(music_heading)

        self.music_player = MusicPlayer(self.db)
        root.addWidget(self.music_player)

        # ----------------------------------------------
        # نوشته پایین
        # ----------------------------------------------

        footer = QLabel(
            "هر کتاب، دریچه‌ای به دنیایی تازه است."
        )

        footer.setObjectName("footerText")
        footer.setAlignment(Qt.AlignCenter)

        root.addWidget(footer)

        # ----------------------------------------------
        # ظاهر داشبورد
        # ----------------------------------------------

        self.setStyleSheet("""

            QWidget#dashboard {
                background: transparent;
            }

            QFrame#datePanel {
                background-color: rgba(5, 29, 51, 220);
                border: 2px solid #D9AD4F;
                border-radius: 17px;
            }

            QLabel#dateText {
                color: #FFFFFF;
                font-size: 13px;
                font-weight: bold;
            }

            QLabel#digitalTime {
                color: #F0C66B;
                font-size: 25px;
                font-weight: bold;
            }

            QLabel#welcomeTitle {
                color: #F2C76A;
                font-size: 27px;
                font-weight: bold;
            }

            QLabel#brandLabel {
                color: #F3D28A;
                font-size: 17px;
                font-weight: bold;
            }

            QLabel#welcomeSubtitle {
                color: #FFFFFF;
                font-size: 12px;
            }

            QFrame#statCard {
                background-color: rgba(5, 31, 54, 225);
                border: 2px solid #C99A42;
                border-radius: 17px;
            }

            QLabel#statIcon {
                color: #F2C76A;
                font-size: 25px;
                font-weight: bold;
            }

            QLabel#statValue {
                color: #FFFFFF;
                font-size: 27px;
                font-weight: bold;
            }

            QLabel#statTitle {
                color: #FFFFFF;
                font-size: 12px;
                font-weight: bold;
            }

            QFrame#quoteCard {
                background-color: rgba(5, 29, 51, 225);
                border: 2px solid #D5A64A;
                border-radius: 20px;
            }

            QLabel#sectionHeading {
                color: #F2C76A;
                font-size: 16px;
                font-weight: bold;
            }

            QLabel#quoteText {
                color: #FFFFFF;
                font-size: 19px;
                font-weight: bold;
            }

            QLabel#quoteAuthor {
                color: #F2C76A;
                font-size: 12px;
            }

            QLabel#footerText {
                color: #F2C76A;
                font-size: 12px;
                font-weight: bold;
            }

        """)

    # --------------------------------------------------
    # به روزرسانی ساعت و تاریخ
    # --------------------------------------------------

    def update_clock(self):

        now = datetime.now()

        self.time_label.setText(
            to_persian_digits(
                now.strftime("%H:%M:%S")
            )
        )

        jy, jm, jd = gregorian_to_jalali(now.year, now.month, now.day)
        self.day_label.setText(
            "تاریخ شمسی: " + to_persian_digits("%04d/%02d/%02d" % (jy, jm, jd))
        )

        self.analog_clock.update()

    # --------------------------------------------------
    # به روزرسانی آمار
    # --------------------------------------------------

    def refresh_stats(self):

        self.book_card.value_label.setText(
            to_persian_digits(
                self.db.scalar(
                    "SELECT COUNT(*) FROM Books"
                )
            )
        )

        self.loan_card.value_label.setText(
            to_persian_digits(
                self.db.scalar(
                    "SELECT COUNT(*) FROM Loans "
                    "WHERE ReturnDate IS NULL"
                )
            )
        )

        self.reading_card.value_label.setText(
            to_persian_digits(
                self.db.scalar(
                    "SELECT COUNT(DISTINCT BookID) "
                    "FROM ReadingSessions"
                )
            )
        )

        self.people_card.value_label.setText(
            to_persian_digits(
                self.db.scalar(
                    "SELECT COUNT(*) FROM Persons "
                    "WHERE IsActive=1"
                )
            )
        )
