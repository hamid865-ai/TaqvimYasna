from datetime import date

# Original Persian library aphorisms. The database can be expanded to 365 entries.
STARTER_QUOTES = [
    "کتاب، پنجره‌ای است رو به جهان‌هایی که هنوز ندیده‌ایم.",
    "هر صفحه، فرصتی تازه برای اندیشیدن است.",
    "خواندن، گفت‌وگویی آرام با ذهن‌های دور و نزدیک است.",
    "گاهی یک جمله می‌تواند مسیر نگاه انسان را عوض کند.",
    "کتاب خوب، پس از بسته‌شدن نیز در ذهن ما ادامه دارد.",
    "دانایی با پرسیدن آغاز می‌شود و با خواندن جان می‌گیرد.",
    "در هر کتاب، راهی تازه برای دیدن زندگی پنهان است.",
    "مطالعه، سرمایه‌گذاری آرامی برای آینده است.",
    "ذهنی که می‌خواند، هرگز در یک افق متوقف نمی‌ماند.",
    "یک کتاب می‌تواند هم‌سفر روزهای تنهایی باشد.",
    "صفحه‌ای که امروز می‌خوانی، شاید پاسخ پرسش فردایت باشد.",
    "کتابخانه، خانه‌ی اندیشه‌های بی‌شمار است.",
    "خواندن، هنر مکث‌کردن در شتاب زندگی است.",
    "هر نویسنده چراغی روشن می‌کند؛ هر خواننده راهی می‌یابد.",
    "کتاب‌ها به ما کمک می‌کنند جهان را از چشم دیگری ببینیم.",
    "اندیشه با مطالعه ریشه می‌دواند و با تجربه شکوفا می‌شود.",
    "برای کشف یک جهان تازه، گاهی فقط باید کتابی را گشود.",
    "مطالعه، سفر بی‌نیاز از بستن چمدان است.",
    "کتاب خوب، پرسش‌های بهتر به همراه می‌آورد.",
    "هر روز چند صفحه، می‌تواند آغاز تغییری بزرگ باشد.",
    "در سکوت کتابخانه، صداهای بسیاری شنیده می‌شوند.",
    "دانش زمانی ارزشمندتر می‌شود که به فهم و مهربانی برسد.",
    "کتاب‌ها گذشته را نگه می‌دارند و آینده را تصورپذیر می‌کنند.",
    "خواندن، تمرین دیدن چیزهایی فراتر از عادت‌هاست.",
    "گاهی بهترین همراه، کتابی است که هنوز نخوانده‌ایم.",
    "هر کتاب دری است؛ کنجکاوی کلید آن است.",
    "مطالعه به روزهای معمولی عمق و رنگ می‌بخشد.",
    "کسی که می‌خواند، فرصت تجربه هزار زندگی را دارد.",
    "اندیشه‌های بزرگ اغلب از خلوتی کوچک آغاز می‌شوند.",
    "کتاب را برای تمام‌کردن نخوان؛ برای فهمیدن بخوان."
]


class QuoteManager:
    def __init__(self, database):
        self.db = database
        self.seed()

    def seed(self):
        with self.db.session() as con:
            for quote in STARTER_QUOTES:
                con.execute(
                    "INSERT OR IGNORE INTO Quotes (QuoteText, Author, Category) VALUES (?, ?, ?)",
                    (quote, "سخن کتابخانه", "کتاب و دانایی")
                )

    def get_today_quote(self):
        today = date.today().isoformat()
        with self.db.session() as con:
            existing = con.execute(
                "SELECT q.QuoteText, q.Author FROM QuoteHistory h "
                "JOIN Quotes q ON q.QuoteID=h.QuoteID WHERE h.DisplayDate=?", (today,)
            ).fetchone()
            if existing:
                return existing["QuoteText"], existing["Author"]

            row = con.execute(
                "SELECT QuoteID, QuoteText, Author FROM Quotes "
                "WHERE IsActive=1 AND QuoteID NOT IN (SELECT QuoteID FROM QuoteHistory) "
                "ORDER BY RANDOM() LIMIT 1"
            ).fetchone()
            if row is None:
                # Start a new cycle only after every active quote has been used.
                con.execute("DELETE FROM QuoteHistory")
                row = con.execute(
                    "SELECT QuoteID, QuoteText, Author FROM Quotes "
                    "WHERE IsActive=1 ORDER BY RANDOM() LIMIT 1"
                ).fetchone()
            if row is None:
                return "هنوز سخنی ثبت نشده است.", ""
            con.execute("INSERT INTO QuoteHistory (QuoteID, DisplayDate) VALUES (?, ?)",
                        (row["QuoteID"], today))
            return row["QuoteText"], row["Author"]

    def count(self):
        return self.db.scalar("SELECT COUNT(*) FROM Quotes WHERE IsActive=1")
