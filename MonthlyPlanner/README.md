# برنامه‌ریز ماهانه | MonthlyPlanner

نسخه اولیه برنامه دسکتاپ فارسی با Python 3.8 و PyQt5، با هدف سازگاری با Windows 7 SP1 و نسخه‌های جدیدتر ویندوز.

## امکانات فعلی
- دوازده صفحه مستقل برای ماه‌های شمسی
- جدول هفتگی و روزانه برای هر ماه
- ویرایش عنوان ستون‌ها و سلول‌ها
- افزودن و حذف سطر و ستون
- بیست تم رنگی
- سربرگ و جمله انگیزشی مستقل برای هر ماه
- انتخاب فونت برنامه
- ذخیره خودکار/دستی اطلاعات در planner_data.json
- خروجی PDF برای ماه انتخابی یا همه ماه‌ها، با قاب تزئینی

## اجرا در ویندوز
Python 3.8 (64-bit) و PyQt5 را نصب کنید، سپس:
```bat
pip install -r requirements.txt
python main.py
```
یا فایل run.bat را اجرا کنید.

## ساخت EXE
در محیط ویندوز و با Python 3.8:
```bat
pip install -r requirements.txt
pyinstaller --noconfirm --clean --windowed --name MonthlyPlanner main.py
```
فایل اجرایی در dist/MonthlyPlanner.exe ساخته می‌شود.

نکته: خروجی GitHub Actions باید روی Windows 7 واقعی آزمایش شود؛ ساخت موفق روی runner به‌تنهایی تضمین سازگاری کامل با تمام نصب‌های Windows 7 نیست.
