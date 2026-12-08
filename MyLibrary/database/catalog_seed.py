# -*- coding: utf-8 -*-
import csv
from pathlib import Path
"""Curated Persian-language starter catalog. Unverified edition-specific fields stay empty."""
CATALOG = [
    ("سووشون", "سیمین دانشور", "روایتی از زندگی زری و یوسف در شیرازِ سال‌های جنگ جهانی دوم؛ داستانی درباره عشق، مقاومت، فشار اجتماعی و ایستادگی در برابر بی‌عدالتی."),
    ("سمفونی مردگان", "عباس معروفی", "سرگذشت خانواده‌ای در اردبیل و تقابل سنت، تعصب و آزادی‌خواهی؛ روایتی چندصدایی از فروپاشی خانواده و سرنوشت برادران."),
    ("کلیدر", "محمود دولت‌آبادی", "رمانی حماسی درباره زندگی روستاییان و عشایر خراسان، خانواده کلمیشی و संघर्ष آنان با فقر، قدرت و دگرگونی‌های اجتماعی."),
    ("جای خالی سلوچ", "محمود دولت‌آبادی", "پس از ناپدیدشدن سلوچ، مرگان و فرزندانش با فقر و دشواری زندگی در روستا روبه‌رو می‌شوند؛ تصویری از تاب‌آوری و فروپاشی مناسبات سنتی."),
    ("چشم‌هایش", "بزرگ علوی", "مدیر مدرسه‌ای در پی کشف راز زنی است که در تابلوی نقاشی استاد ماکان حضور دارد؛ داستانی درباره عشق، سیاست و مبارزه."),
    ("بوف کور", "صادق هدایت", "روایت ذهنی و کابوس‌وار راوی از تنهایی، اضطراب، عشق و مرگ؛ اثری نمادین و تأثیرگذار در ادبیات داستانی مدرن فارسی."),
    ("مدیر مدرسه", "جلال آل‌احمد", "معلمی که مدیر مدرسه‌ای می‌شود، درگیر فساد اداری، کمبود امکانات و تناقض‌های نظام آموزشی می‌شود."),
    ("تنگسیر", "صادق چوبک", "زاری‌محمد پس از پایمال‌شدن حقش تصمیم به مقابله می‌گیرد؛ داستانی از عدالت‌خواهی و مناسبات اجتماعی جنوب ایران."),
    ("همسایه‌ها", "احمد محمود", "زندگی خالد نوجوان در اهوازِ سال‌های ملی‌شدن نفت با فقر، بلوغ و بیداری سیاسی درهم می‌آمیزد."),
    ("آتش بدون دود", "نادر ابراهیمی", "روایتی گسترده از زندگی مردم ترکمن‌صحرا، عشق، مبارزه و تحولات اجتماعی در چند نسل."),
    ("سال بلوا", "عباس معروفی", "زندگی نوشافرین در شهری کوچک و در دوره‌ای پرآشوب؛ داستانی درباره عشق، قدرت، سرکوب و سرنوشت زنان."),
    ("چراغ‌ها را من خاموش می‌کنم", "زویا پیرزاد", "کلاریس، مادر ارمنی ساکن آبادان، در روزمرگی خانواده و آشنایی با همسایه‌ای تازه، خواسته‌ها و هویت فردی خود را بازمی‌یابد."),
    ("من او", "رضا امیرخانی", "داستانی درباره عشق و خانواده در تهران قدیم، با نگاهی به سنت، ایمان، طبقات اجتماعی و گذر زمان."),
    ("بامداد خمار", "فتانه حاج‌سیدجوادی", "روایت دلدادگی محبوبه به رحیم و پیامدهای انتخابی که فاصله طبقاتی و تفاوت جهان‌بینی آن را دشوار می‌کند."),
    ("دایی جان ناپلئون", "ایرج پزشکزاد", "در خانه‌ای قدیمی، سوءظن‌های دایی جان و ماجراهای خانواده با طنزی گزنده، جامعه و توهم توطئه را به تصویر می‌کشد."),
    ("شازده احتجاب", "هوشنگ گلشیری", "آخرین بازمانده یک خاندان قاجاری در خاطرات و هذیان‌های خود با زوال قدرت، خشونت و گذشته خانوادگی روبه‌رو می‌شود."),
    ("شوهر آهو خانم", "علی‌محمد افغانی", "زندگی خانوادگی سیدمیران و ورود زنی دیگر، تعارض عشق، عرف و جایگاه اجتماعی زنان را آشکار می‌کند."),
    ("یک عاشقانه آرام", "نادر ابراهیمی", "روایت رابطه زن و مردی که می‌کوشند عشق را در زندگی روزمره، گفت‌وگو و مسئولیت‌پذیری زنده نگه دارند."),
    ("روی ماه خداوند را ببوس", "مصطفی مستور", "پژوهشگری درگیر پرسش‌های ایمان، مرگ و معنای زندگی می‌شود و در مسیر تحقیق، باورهای خود را بازمی‌سنجد."),
    ("قیدار", "رضا امیرخانی", "داستان مردی جوانمرد در تهران قدیم که مرام، رفاقت و مسئولیت اخلاقی را در برابر دشواری‌ها می‌آزماید."),
    ("پاییز فصل آخر سال است", "نسیم مرعشی", "سه زن جوان در آستانه تغییرهای مهم زندگی، با عشق، مهاجرت، دوستی و انتخاب‌های دشوار روبه‌رو هستند."),
    ("خاما", "یوسف علیخانی", "روایتی از عشق و زندگی در فضای روستایی و کوهستانی، با تکیه بر زبان و فرهنگ بومی."),
    ("جایزه", "هوشنگ مرادی کرمانی", "مجموعه‌ای از روایت‌های طنزآمیز و انسانی درباره زندگی روزمره و تجربه‌های مردم عادی."),
    ("قصه‌های مجید", "هوشنگ مرادی کرمانی", "ماجراهای شیرین و گاه تلخ نوجوانی به نام مجید و مادربزرگش، با نگاهی طنزآمیز به مدرسه و زندگی."),
    ("ماهی سیاه کوچولو", "صمد بهرنگی", "ماهی کوچکی برای شناخت جهان از جویبار خود بیرون می‌رود و در مسیر، شجاعت و استقلال را می‌آموزد."),
    ("حماسه گیلگمش", "ناشناس", "روایت کهن پادشاه اوروک و سفر او در جست‌وجوی دوستی، معنای مرگ و راز جاودانگی."),
    ("شاهنامه", "ابوالقاسم فردوسی", "روایت منظوم اسطوره‌ها، پهلوانان و پادشاهان ایران از آغاز جهان تا پایان دوره ساسانی."),
    ("مثنوی معنوی", "مولانا جلال‌الدین محمد بلخی", "مجموعه‌ای از حکایت‌ها و تمثیل‌های عرفانی و اخلاقی درباره شناخت خویشتن، عشق و حقیقت."),
    ("گلستان", "سعدی", "آمیزه‌ای از حکایت‌های کوتاه، نثر آهنگین و شعر که تجربه‌های اخلاقی و اجتماعی را با طنز و حکمت بیان می‌کند."),
    ("بوستان", "سعدی", "منظومه‌ای اخلاقی درباره عدالت، احسان، عشق، تواضع و شیوه درست زندگی."),
    ("غرور و تعصب", "جین آستن", "الیزابت بنت و آقای دارسی در برخورد با پیش‌داوری‌ها و تفاوت‌های طبقاتی، شناخت تازه‌ای از خود و دیگری پیدا می‌کنند."),
    ("بینوایان", "ویکتور هوگو", "ژان والژان پس از سال‌ها زندان در پی رستگاری است؛ رمانی درباره عدالت، فقر، شفقت و انقلاب."),
    ("جنایت و مکافات", "فئودور داستایفسکی", "دانشجویی فقیر پس از ارتکاب قتل با عذاب وجدان، پیامدهای اخلاقی و امکان رستگاری روبه‌رو می‌شود."),
    ("ابله", "فئودور داستایفسکی", "شاهزاده میشکین با صداقت و مهربانی خود وارد جامعه‌ای پر از رقابت، منفعت‌طلبی و آشفتگی عاطفی می‌شود."),
    ("برادران کارامازوف", "فئودور داستایفسکی", "قتل پدر خانواده سه برادر را درگیر پرسش‌هایی درباره ایمان، آزادی، مسئولیت و اخلاق می‌کند."),
    ("جنگ و صلح", "لئو تولستوی", "زندگی چند خانواده اشرافی روسیه در دوران جنگ‌های ناپلئونی، در پیوند با عشق، تاریخ و انتخاب‌های فردی روایت می‌شود."),
    ("آنا کارنینا", "لئو تولستوی", "رابطه آنا و ورونسکی در برابر قواعد اجتماعی قرار می‌گیرد و در کنار آن زندگی خانوادگی و معنوی لوین دنبال می‌شود."),
    ("شازده کوچولو", "آنتوان دو سنت‌اگزوپری", "خلبانی در بیابان با شاهزاده‌ای کوچک آشنا می‌شود که با سفر میان سیاره‌ها درباره دوستی، عشق و مسئولیت می‌آموزد."),
    ("بیگانه", "آلبر کامو", "مورسو با بی‌تفاوتی ظاهری به رویدادهای زندگی و محاکمه‌ای که پس از قتل تجربه می‌کند، با پوچی و قضاوت جامعه روبه‌رو می‌شود."),
    ("طاعون", "آلبر کامو", "شیوع بیماری در شهری محصور، واکنش‌های گوناگون انسان‌ها به رنج، همبستگی و مسئولیت جمعی را آشکار می‌کند."),
    ("۱۹۸۴", "جورج اورول", "وینستون اسمیت در جامعه‌ای تمامیت‌خواه می‌کوشد حقیقت و آزادی اندیشه را از سلطه حکومت مراقبت کند."),
    ("مزرعه حیوانات", "جورج اورول", "شورش حیوانات علیه صاحب مزرعه به حکومتی تازه می‌انجامد که آرمان‌های برابری را به تدریج وارونه می‌کند."),
    ("دنیای سوفی", "یوستین گردر", "دختری نوجوان با نامه‌هایی رازآلود وارد سفری داستانی در تاریخ فلسفه و پرسش‌های بنیادین انسان می‌شود."),
    ("کیمیاگر", "پائولو کوئیلو", "چوپانی جوان برای یافتن گنجی دوردست سفر می‌کند و در مسیر درباره رؤیا، نشانه‌ها و شناخت خویشتن می‌آموزد."),
    ("ملت عشق", "الیف شافاک", "داستان معاصر زنی کتاب‌خوان با روایت شمس و مولانا درهم می‌آمیزد و عشق و دگرگونی درونی را می‌کاود."),
    ("مردی به نام اوه", "فردریک بکمن", "مردی سخت‌گیر و تنها با ورود همسایه‌های تازه، آرام‌آرام دوباره با جامعه و معنای زندگی پیوند می‌خورد."),
    ("کتابخانه نیمه‌شب", "مت هیگ", "زنی میان زندگی و مرگ وارد کتابخانه‌ای می‌شود که هر کتاب امکان تجربه زندگی دیگری را پیش روی او می‌گذارد."),
    ("جزء از کل", "استیو تولتز", "روایت پرماجرای پدر و پسری با طنز تلخ، روابط خانوادگی، هویت و معنای آزادی را دنبال می‌کند."),
    ("هنر شفاف اندیشیدن", "رولف دوبلی", "مجموعه‌ای از خطاهای شناختی رایج را معرفی می‌کند تا خواننده در تصمیم‌گیری و قضاوت دقیق‌تر عمل کند."),
    ("انسان در جست‌وجوی معنا", "ویکتور فرانکل", "نویسنده با تکیه بر تجربه اردوگاه‌های کار اجباری و روان‌درمانی، نقش معنا را در تاب‌آوری انسان بررسی می‌کند."),
    ("تاریخچه تقریباً همه‌چیز", "بیل برایسن", "سفری عمومی و طنزآمیز در تاریخ علم، از کیهان و زمین تا حیات و دانشمندان."),
]

# Edition-specific data is included only where a retailer/catalog record identified
# the exact Persian edition. Print numbers remain blank when not verified.
DETAILS = {
    "سووشون": {
        "publisher": "خوارزمی", "year": 1404, "pages": 307,
        "isbn": "9789644870057", "edition": "چاپ چهل‌ونهم",
        "cover": "https://titigift.com/images/thumbs/0004942_-_550.jpeg"
    },
    "سمفونی مردگان": {
        "publisher": "ققنوس", "year": 1380, "pages": 350,
        "isbn": "9789643113442",
        "cover": "https://baranmarket.com/cdn/shop/files/Symphony_of_the_Dead_1024x1024.jpg?v=1757971295"
    },
    "چشم‌هایش": {
        "publisher": "نگاه", "year": 1398, "pages": 272,
        "isbn": "9789646736597", "edition": "چاپ ۳۴",
        "cover": "https://setare.com/files/1400/09/03/%D8%A7%D8%AE%D8%B1.jpg"
    },
    "چراغ‌ها را من خاموش می‌کنم": {
        "publisher": "نشر مرکز", "year": 1396, "pages": 296,
        "isbn": "9789643056568", "edition": "چاپ ۷۶",
        "cover": "https://bookflix.ir/wp-content/uploads/2022/10/%DA%86%D8%B1%D8%A7%D8%BA%E2%80%8C%D9%87%D8%A7-%D8%B1%D8%A7-%D9%85%D9%86-%D8%AE%D8%A7%D9%85%D9%88%D8%B4-%D9%85%DB%8C%E2%80%8C%DA%A9%D9%86%D9%851.png"
    },
    "دایی جان ناپلئون": {
        "publisher": "فرهنگ معاصر", "year": 1396, "pages": 700,
        "isbn": "9786001051197", "edition": "چاپ ۱",
        "cover": "https://covers.openlibrary.org/b/isbn/9786001051197-L.jpg"
    },
    "جای خالی سلوچ": {
        "publisher": "نشر چشمه", "year": 1400, "pages": 410,
        "isbn": "9789646194267", "edition": "چاپ ۴۴",
        "cover": "https://covers.openlibrary.org/b/isbn/9789646194267-L.jpg"
    },
    "بوف کور": {
        "publisher": "سیمرغ", "year": 1372, "pages": 112,
        "edition": "چاپ ۱",
        "cover": "https://m.media-amazon.com/images/S/compressed.photo.goodreads.com/books/1721711004i/1907184.jpg"
    },
}

def seed_catalog(database):
    """Seed 51 curated titles plus 449 editable records without overwriting user data."""
    inserted = 0
    with database.session() as connection:
        for title, author, summary in CATALOG:
            details = DETAILS.get(title, {})
            exists = connection.execute(
                "SELECT BookID FROM Books WHERE Title=? COLLATE NOCASE LIMIT 1",
                (title,)
            ).fetchone()
            # Never alter a pre-existing user record, even when its title matches.
            if exists:
                continue
            known_isbn = details.get("isbn")
            if known_isbn and connection.execute(
                "SELECT BookID FROM Books WHERE ISBN=? LIMIT 1", (known_isbn,)
            ).fetchone():
                continue
            publisher_id = None
            publisher_name = details.get("publisher")
            if publisher_name:
                pub = connection.execute(
                    "SELECT PublisherID FROM Publishers WHERE PublisherName=?",
                    (publisher_name,)
                ).fetchone()
                publisher_id = pub["PublisherID"] if pub else connection.execute(
                    "INSERT INTO Publishers(PublisherName) VALUES(?)", (publisher_name,)
                ).lastrowid
            author_row = connection.execute(
                "SELECT AuthorID FROM Authors WHERE FullName=? COLLATE NOCASE LIMIT 1",
                (author,)
            ).fetchone()
            author_id = author_row["AuthorID"] if author_row else connection.execute(
                "INSERT INTO Authors(FullName) VALUES(?)", (author,)
            ).lastrowid
            category_name = "عمومی"
            category = connection.execute(
                "SELECT CategoryID FROM Categories WHERE CategoryName=?", (category_name,)
            ).fetchone()
            category_id = category["CategoryID"] if category else connection.execute(
                "INSERT INTO Categories(CategoryName) VALUES(?)", (category_name,)
            ).lastrowid
            book_id = connection.execute(
                """INSERT INTO Books
                   (Title, ISBN, PublisherID, PublicationYear, Edition, PageCount,
                    Language, CategoryID, CoverPath, Description, Status)
                   VALUES (?, ?, ?, ?, ?, ?, 'فارسی', ?, ?, ?, 'available')""",
                (title, details.get("isbn"), publisher_id, details.get("year"),
                 details.get("edition"), details.get("pages"), category_id,
                 details.get("cover"), summary)
            ).lastrowid
            connection.execute(
                "INSERT INTO BookAuthors(BookID, AuthorID, Role) VALUES(?, ?, 'author')",
                (book_id, author_id)
            )
            inserted += 1

        # Import the editable starter catalog. Cover images and retailer descriptions
        # are intentionally omitted; users can add or edit them inside HomeLib.
        catalog_path = Path(__file__).resolve().parent.parent / "data" / "catalog_450.csv"
        if catalog_path.is_file():
            with catalog_path.open("r", encoding="utf-8-sig", newline="") as catalog_file:
                for item in csv.DictReader(catalog_file):
                    title = (item.get("Title") or "").strip()
                    author = (item.get("Author") or "").strip()
                    if not title or not author:
                        continue
                    exists = connection.execute(
                        "SELECT BookID FROM Books WHERE Title=? COLLATE NOCASE LIMIT 1",
                        (title,)
                    ).fetchone()
                    if exists:
                        continue
                    isbn = (item.get("ISBN") or "").strip() or None
                    if isbn and connection.execute(
                        "SELECT BookID FROM Books WHERE ISBN=?", (isbn,)
                    ).fetchone():
                        continue

                    publisher_name = (item.get("Publisher") or "").strip()
                    publisher_id = None
                    if publisher_name:
                        pub = connection.execute(
                            "SELECT PublisherID FROM Publishers WHERE PublisherName=?",
                            (publisher_name,)
                        ).fetchone()
                        publisher_id = pub["PublisherID"] if pub else connection.execute(
                            "INSERT INTO Publishers(PublisherName) VALUES(?)", (publisher_name,)
                        ).lastrowid

                    category_name = (item.get("Category") or "عمومی").strip() or "عمومی"
                    category = connection.execute(
                        "SELECT CategoryID FROM Categories WHERE CategoryName=?",
                        (category_name,)
                    ).fetchone()
                    category_id = category["CategoryID"] if category else connection.execute(
                        "INSERT INTO Categories(CategoryName) VALUES(?)", (category_name,)
                    ).lastrowid

                    author_row = connection.execute(
                        "SELECT AuthorID FROM Authors WHERE FullName=? COLLATE NOCASE LIMIT 1",
                        (author,)
                    ).fetchone()
                    author_id = author_row["AuthorID"] if author_row else connection.execute(
                        "INSERT INTO Authors(FullName) VALUES(?)", (author,)
                    ).lastrowid

                    def optional_int(value):
                        value = (value or "").strip()
                        try:
                            number = int(value)
                            return number if number > 0 else None
                        except (TypeError, ValueError):
                            return None

                    year = optional_int(item.get("PublicationYear"))
                    pages = optional_int(item.get("PageCount"))
                    connection.execute(
                        """INSERT INTO Books
                           (Title, ISBN, PublisherID, PublicationYear, Edition, PageCount,
                            Language, CategoryID, Description, Status)
                           VALUES (?, ?, ?, ?, ?, ?, 'فارسی', ?, ?, 'available')""",
                        (title, isbn, publisher_id, year,
                         (item.get("Edition") or "").strip() or None,
                         pages, category_id,
                         (item.get("Description") or "").strip() or None)
                    )
                    book_id = connection.execute(
                        "SELECT last_insert_rowid()"
                    ).fetchone()[0]
                    connection.execute(
                        "INSERT INTO BookAuthors(BookID, AuthorID, Role) VALUES(?, ?, 'author')",
                        (book_id, author_id)
                    )

                    translator = (item.get("Translator") or "").strip()
                    if translator:
                        translator_row = connection.execute(
                            "SELECT AuthorID FROM Authors WHERE FullName=? COLLATE NOCASE LIMIT 1",
                            (translator,)
                        ).fetchone()
                        translator_id = translator_row["AuthorID"] if translator_row else connection.execute(
                            "INSERT INTO Authors(FullName) VALUES(?)", (translator,)
                        ).lastrowid
                        connection.execute(
                            "INSERT OR IGNORE INTO BookAuthors(BookID, AuthorID, Role) VALUES(?, ?, 'translator')",
                            (book_id, translator_id)
                        )
                    inserted += 1
    return inserted
