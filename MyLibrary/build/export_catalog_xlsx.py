# -*- coding: utf-8 -*-
"""Create the editable 500-book Excel workbook for HomeLib."""
import argparse
import csv
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from database.catalog_seed import CATALOG, DETAILS  # noqa: E402

HEADERS = [
    "عنوان کتاب", "نویسنده", "مترجم", "ناشر", "سال انتشار",
    "نوبت چاپ", "تعداد صفحات", "شابک", "دسته‌بندی", "خلاصه کتاب", "منبع"
]


def build(output_path):
    rows = []
    for title, author, summary in CATALOG:
        detail = DETAILS.get(title, {})
        rows.append([
            title, author, "", detail.get("publisher", ""),
            detail.get("year", ""), detail.get("edition", ""),
            detail.get("pages", ""), detail.get("isbn", ""),
            "عمومی", summary, "فهرست آغازین HomeLib"
        ])

    csv_path = ROOT / "data" / "catalog_450.csv"
    with csv_path.open("r", encoding="utf-8-sig", newline="") as source:
        for item in csv.DictReader(source):
            rows.append([
                item.get("Title", ""), item.get("Author", ""),
                item.get("Translator", ""), item.get("Publisher", ""),
                item.get("PublicationYear", ""), item.get("Edition", ""),
                item.get("PageCount", ""), item.get("ISBN", ""),
                item.get("Category", "عمومی"), item.get("Description", ""),
                item.get("Source", "Taaghche")
            ])

    if len(rows) != 500:
        raise RuntimeError("Expected 500 rows, found {}".format(len(rows)))

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "فهرست ۵۰۰ کتاب"
    sheet.sheet_view.rightToLeft = True
    sheet.append(HEADERS)
    for row in rows:
        sheet.append(row)

    header_fill = PatternFill("solid", fgColor="173B58")
    header_font = Font(name="Tahoma", bold=True, color="FFFFFF")
    for cell in sheet[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    sheet.row_dimensions[1].height = 30
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    widths = [34, 25, 22, 24, 14, 16, 14, 20, 24, 70, 32]
    for index, width in enumerate(widths, 1):
        sheet.column_dimensions[get_column_letter(index)].width = width
    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            cell.font = Font(name="Tahoma", size=10)
            cell.alignment = Alignment(
                horizontal="right", vertical="top", wrap_text=True
            )

    guide = workbook.create_sheet("راهنما")
    guide.sheet_view.rightToLeft = True
    guide.append(["موضوع", "توضیحات"])
    notes = [
        ("تعداد رکورد", "۵۰۰ عنوان: فهرست آغازین HomeLib به‌علاوه ۴۴۹ رکورد کتاب‌شناختی."),
        ("جلد کتاب", "تصویر جلد عمداً وارد نشده است؛ می‌توانی از داخل نرم‌افزار جلد را انتخاب کنی."),
        ("اطلاعات ناقص", "مترجم، ناشر، شابک، نوبت چاپ و خلاصه در موارد فاقد داده خالی گذاشته شده‌اند تا خودت ویرایش کنی."),
        ("منبع رکوردهای افزوده", "فراداده کتاب‌ها از یک مجموعه داده عمومی گردآوری‌شده از Taaghche انتخاب شده است؛ متن معرفی و تصویر جلد آن مجموعه کپی نشده است."),
        ("حفظ اطلاعات", "ورود اولیه، رکورد هم‌عنوان موجود را رد می‌کند و اطلاعات کتاب‌های شخصی را بازنویسی یا حذف نمی‌کند."),
    ]
    for row in notes:
        guide.append(row)
    for cell in guide[1]:
        cell.fill = header_fill
        cell.font = header_font
    guide.column_dimensions["A"].width = 28
    guide.column_dimensions["B"].width = 110
    for row in guide.iter_rows():
        for cell in row:
            cell.font = Font(name="Tahoma", size=10, bold=(cell.row == 1))
            cell.alignment = Alignment(horizontal="right", vertical="top", wrap_text=True)
    guide.freeze_panes = "A2"

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(str(output_path))
    return len(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    print("Created workbook with {} books: {}".format(build(args.output), args.output))
