
from datetime import datetime
import math

from PyQt5.QtCore import Qt, QTimer, QPointF, pyqtSignal
from PyQt5.QtGui import (
    QPixmap, QPainter, QPen, QBrush, QColor, QFont
)
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QGridLayout, QSizePolicy, QPushButton
)

from config import BACKGROUND_PATH
from ui.theme_manager import get_theme, dashboard_stylesheet, background_for_theme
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
        self.theme_id = "classic"

    def apply_theme(self, theme_id):
        self.theme_id = theme_id
        self.update()

    def paintEvent(self, event):

        side = min(self.width(), self.height())

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        theme = get_theme(self.theme_id)

        painter.translate(
            self.width() / 2,
            self.height() / 2
        )

        painter.scale(side / 200.0, side / 200.0)

        # صفحه ساعت
        painter.setBrush(QColor(theme["window"]))
        painter.setPen(
            QPen(QColor(theme["accent"]), 5)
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
                    QPen(QColor(theme["accent_text"]), 3)
                )
                painter.drawLine(0, -82, 0, -91)
            else:
                painter.setPen(
                    QPen(QColor(theme["muted"]), 1)
                )
                painter.drawLine(0, -87, 0, -91)

            painter.restore()

        # اعداد ساعت: موقعیت‌دهی روی محیط دایره و نگه‌داشتن جهت نوشته‌ها
        painter.setPen(QColor(theme["accent_text"]))
        painter.setFont(QFont("Tahoma", 11, QFont.Bold))
        number_radius = 74
        for number in range(1, 13):
            angle = math.radians(number * 30 - 90)
            cx = math.cos(angle) * number_radius
            cy = math.sin(angle) * number_radius
            painter.drawText(
                int(cx - 11), int(cy - 11), 22, 22,
                Qt.AlignCenter, to_persian_digits(number)
            )

        # محاسبه زاویه عقربه ها
        second = now.second
        minute = now.minute + second / 60.0
        hour = (now.hour % 12) + minute / 60.0

        # عقربه ساعت
        painter.save()
        painter.rotate(hour * 30)

        painter.setPen(
            QPen(QColor(theme["accent_text"]), 7,
                 Qt.SolidLine, Qt.RoundCap)
        )
        painter.drawLine(0, 8, 0, -48)
        painter.restore()

        # عقربه دقیقه
        painter.save()
        painter.rotate(minute * 6)

        painter.setPen(
            QPen(QColor(theme["accent"]), 4,
                 Qt.SolidLine, Qt.RoundCap)
        )
        painter.drawLine(0, 10, 0, -70)
        painter.restore()

        # عقربه ثانیه
        painter.save()
        painter.rotate(second * 6)

        painter.setPen(
            QPen(QColor(theme["accent"]), 1.5,
                 Qt.SolidLine, Qt.RoundCap)
        )
        painter.drawLine(0, 15, 0, -78)
        painter.restore()

        # مرکز ساعت
        painter.setBrush(QColor(theme["accent"]))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(
            QPointF(0, 0), 6, 6
        )

        painter.end()



# --------------------------------------------------
# چرخ منوی جادویی داشبورد
# --------------------------------------------------

class MagicMenuWheel(QWidget):
    groupSelected = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("magicMenuWheel")
        self.setMinimumHeight(260)
        self.setMaximumHeight(280)
        self.rotation = 0.0
        self.buttons = []
        self.labels = [
            ("کتابخانه", "کتابخانه و اطلاعات پایه"),
            ("امانت", "امانت و پیگیری"),
            ("مطالعه", "مطالعه و ارزیابی"),
            ("ابزارها", "جستجو و ابزارها"),
        ]
        for label, group in self.labels:
            button = QPushButton(label, self)
            button.setObjectName("magicWheelButton")
            button.setCursor(Qt.PointingHandCursor)
            button.setFixedSize(116, 48)
            button.clicked.connect(
                lambda checked=False, selected=group: self.groupSelected.emit(selected)
            )
            self.buttons.append(button)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.rotate_wheel)
        self.timer.start(55)

    def rotate_wheel(self):
        self.rotation = (self.rotation + 1.8) % 360
        self._position_buttons()
        self.update()

    def resizeEvent(self, event):
        self._position_buttons()
        super().resizeEvent(event)

    def _position_buttons(self):
        cx = self.width() / 2.0
        cy = self.height() / 2.0
        radius = min(100, max(76, self.width() * 0.20))
        for index, button in enumerate(self.buttons):
            angle = math.radians(self.rotation + index * 90 - 90)
            x = cx + math.cos(angle) * radius - button.width() / 2
            y = cy + math.sin(angle) * radius - button.height() / 2
            button.move(int(x), int(y))
            button.raise_()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        cx, cy = self.width() / 2.0, self.height() / 2.0
        radius = min(78, max(58, self.width() * 0.19))
        painter.setPen(QPen(QColor("#d4ae69"), 2))
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(QPointF(cx, cy), radius + 36, radius + 36)
        painter.setPen(QPen(QColor(212, 174, 105, 110), 1, Qt.DashLine))
        painter.drawEllipse(QPointF(cx, cy), radius - 31, radius - 31)
        painter.setPen(QColor("#ffe4a3"))
        painter.setFont(QFont("Tahoma", 10, QFont.Bold))
        painter.drawText(int(cx - 65), int(cy - 14), 130, 28,
                         Qt.AlignCenter, "منوی جادویی")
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
    magicGroupSelected = pyqtSignal(str)

    def __init__(self, database, parent=None, current_user=None):
        super().__init__(parent)

        self.db = database
        self.current_user = current_user or {}
        self.theme_id = "classic"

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
                QColor(get_theme(self.theme_id)["window"])
            )

        painter.end()

    def apply_theme(self, theme_id):
        """Switch dashboard artwork and component colors."""
        self.theme_id = theme_id
        self.background_pixmap = QPixmap(str(background_for_theme(theme_id)))
        if self.background_pixmap.isNull() and theme_id == "classic":
            self.background_pixmap = QPixmap(str(BACKGROUND_PATH))
        self.analog_clock.apply_theme(theme_id)
        self.magic_wheel.setVisible(theme_id == "magic")
        for card in (self.book_card, self.loan_card, self.reading_card, self.people_card):
            card_layout = card.layout()
            if theme_id == "magic":
                card_layout.setContentsMargins(5, 5, 5, 5)
                card_layout.setSpacing(2)
            else:
                card_layout.setContentsMargins(8, 12, 8, 12)
                card_layout.setSpacing(5)
        if theme_id == "magic":
            self.analog_clock.setFixedSize(112, 112)
        else:
            self.analog_clock.setMinimumSize(125, 125)
            self.analog_clock.setMaximumSize(175, 175)
        self.setStyleSheet(dashboard_stylesheet(theme_id))
        self.update()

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

        title = QLabel("خانه کتاب")
        title.setObjectName("welcomeTitle")
        title.setAlignment(Qt.AlignCenter)

        subtitle = QLabel("HomeLib")
        subtitle.setObjectName("brandLabel")
        subtitle.setAlignment(Qt.AlignCenter)

        motto = QLabel(
            "کتاب، دوست همیشگی انسان است..."
        )
        motto.setObjectName("welcomeSubtitle")
        motto.setAlignment(Qt.AlignCenter)

        greeting_name = self.current_user.get("DisplayName", "").strip()
        greeting_text = ("خوش آمدی، " + greeting_name + " عزیز!") if greeting_name else "به خانه کتاب خوش آمدید"
        self.welcome_greeting = QLabel(greeting_text)
        self.welcome_greeting.setObjectName("welcomeGreeting")
        self.welcome_greeting.setAlignment(Qt.AlignCenter)
        self.welcome_greeting.setWordWrap(True)

        title_box.addStretch(1)
        title_box.addWidget(self.welcome_greeting)
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        title_box.addWidget(motto)
        title_box.addStretch(1)

        header.addLayout(title_box, 2)

        root.addLayout(header)

        self.magic_wheel = MagicMenuWheel()
        self.magic_wheel.groupSelected.connect(self.magicGroupSelected.emit)
        root.addWidget(self.magic_wheel, 0, Qt.AlignHCenter)
        self.magic_wheel.hide()

        # ----------------------------------------------
        # کارت های آماری
        # ----------------------------------------------

        stats = QGridLayout()
        stats.setSpacing(6)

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

        self.stats_panel = QWidget()
        self.stats_panel.setLayout(stats)
        root.addWidget(self.stats_panel)

        # ----------------------------------------------
        # سخن روز
        # ----------------------------------------------

        quote_frame = QFrame()
        quote_frame.setObjectName("quoteCard")

        quote_layout = QVBoxLayout(quote_frame)
        quote_layout.setContentsMargins(
            14, 7, 14, 7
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

        self.quote_frame = quote_frame
        root.addWidget(quote_frame, 0)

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

        self.apply_theme("classic")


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
                    "SELECT COUNT(DISTINCT LoanID) FROM Loans "
                    "WHERE COALESCE(TRIM(ReturnDate),'')='' "
                )
            )
        )

        self.reading_card.value_label.setText(
            to_persian_digits(
                self.db.scalar(
                    "SELECT COUNT(DISTINCT r.BookID) "
                    "FROM ReadingSessions r "
                    "WHERE NOT EXISTS (SELECT 1 FROM StudyExclusions x "
                    "WHERE x.UserID=r.UserID AND x.BookID=r.BookID)"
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
