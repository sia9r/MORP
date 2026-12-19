# راهنمای اعمال Update MORP 1.4.0

این بسته Update تجمیعی است و تمام فایل‌های جدید و اصلاح‌شده نسبت به MORP 1.1.0 را دارد. بنابراین اگر Updateهای 1.2.0 و 1.3.0 را اعمال نکرده‌ای، نیازی به اعمال جداگانه آن‌ها نیست.

## روش اعمال
1. از پوشه MORP فعلی پشتیبان بگیر.
2. ZIP با نام `MORP-Update-v1.4.0.zip` را در ریشه مخزن MORP استخراج کن.
3. ساختار ZIP از ریشه مخزن شروع می‌شود و پوشه تو در توی `MORP/MORP` ندارد.
4. فایل‌های جدید/تغییرکرده را به GitHub commit کن.
5. برای نصب وابستگی‌ها و اجرای تست‌ها:

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

6. برای Release Audit:

```bash
python -m metaheuristic_lab.validation.release_audit --dimension 3 --max-evals 32 --seed 17 --population-size 5 --output-dir results/release-audit-v1.4
```

## محتویات پژوهشی مهم
- PySOA به‌عنوان الگوریتم محوری در Registry ثبت شده است.
- ۱۴ نام رقیب مقاله PySOA در Registry موجودند؛ GWO و WOA از قبل موجود بودند.
- TS، COVIDOA و xSCMA-ES در Batch 03 اضافه شده‌اند؛ xSCMA-ES هنوز provisional است.
- گزارش Word و Excel نتایج منتشرشده مقاله و یک پایلوت ۵ اجرای PySOA روی F1 در `docs/research/pysoa_reproduction/` قرار دارد.

## محدودیت مهم
این نسخه Full Re-run مقاله را ادعا نمی‌کند. ۲۳ تابع کلاسیک مقاله باید با ۱۷ تابع فعلی MORP تطبیق داده شوند؛ CEC 2017/2019 هنوز certification رسمی مستقل ندارند؛ و چند baseline نیازمند parity با MATLAB نویسندگان‌اند. جزئیات در `docs/research/pysoa_reproduction/README.fa.md` است.

## Full project
برای نصب تمیز کل پروژه از `MORP-Full-v1.4.0.zip` استفاده کن. Update را روی Full استخراج نکن.
