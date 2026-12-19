# اجرای بازتولیدپذیر مقاله PySOA در MORP 1.6.0

این workflow، ماتریس آزمایش مقاله PySOA را به قطعه‌های کوچک‌تر تقسیم می‌کند، امکان ادامه اجرای قطع‌شده را می‌دهد و در پایان خروجی خام، منحنی همگرایی نمونه‌برداری‌شده، تحلیل Friedman/Wilcoxon، گزارش و provenance می‌سازد.

## سه مجموعه و پروتکل

| مجموعه | توابع/سلول‌ها | بعد | اجرا در هر سلول | NFE در هر اجرا |
|---|---:|---|---:|---:|
| Classical | ۲۳ | ابعاد ثابت مقاله؛ F1–F13 در D=30 و F14–F23 در ابعاد ثابت | ۳۰ | ۱۵٬۰۰۰ |
| CEC 2017 | ۲۹ × ۴ = ۱۱۶ | ۱۰، ۳۰، ۵۰، ۱۰۰ | ۳۰ | ۱۵٬۰۰۰ |
| CEC 2019 | ۱۰ | پروتکل رسمی 100-Digit با بعد اختصاصی هر تابع | ۳۰ | ۱۵٬۰۰۰ |

مجموع ماتریس کامل با ۱۵ الگوریتم (۱۴ مقایسه‌گر + PySOA): **۶۷٬۰۵۰ اجرای مستقل و ۱٬۰۰۵٬۷۵۰٬۰۰۰ ارزیابی تابع هدف**. اجرا به ۵۲ قطعه کوچک تقسیم می‌شود تا محدودیت هر Job در MORP نقض نشود.

## شروع بدون اجرای سنگین

از ریشه پروژه:

```bash
python -m metaheuristic_lab.research.pysoa_reproduction --plan-only
python -m metaheuristic_lab.research.pysoa_reproduction --suite classical --smoke
```

Smoke Test دو اجرای مستقل و ۳۰۰ ارزیابی برای هر الگوریتم/تابع انجام می‌دهد؛ این آزمون فقط برای بررسی سلامت pipeline است و نتیجه پژوهشی مقاله محسوب نمی‌شود.

## اجرای کامل

ابتدا یک‌بار `Start MORP.bat`، `Start MORP.command` یا `start_morp.sh` را اجرا کنید. راه‌انداز در صورت نیاز Provider را در `.venv` اختصاصی MORP نصب می‌کند؛ پیام مجوز GPL-3.0-only را بخوانید و برای نصب Enter بزنید. نیازی به اجرای دستی pip نیست.

سپس:

```bash
.venv/bin/python -m metaheuristic_lab.research.pysoa_reproduction --suite all
```

در Windows:

```powershell
.venv\Scripts\python.exe -m metaheuristic_lab.research.pysoa_reproduction --suite all
```

برای اجراهای جداگانه:

```bash
.venv/bin/python -m metaheuristic_lab.research.pysoa_reproduction --suite classical
.venv/bin/python -m metaheuristic_lab.research.pysoa_reproduction --suite cec2017
.venv/bin/python -m metaheuristic_lab.research.pysoa_reproduction --suite cec2019
```

برای ادامه اجرای نیمه‌تمام، همان `--output-dir` قبلی را دوباره بدهید. قطعه‌هایی که manifest و checksum معتبر دارند رد می‌شوند. `--force` همه قطعه‌های قبلی همان پوشه را از نو اجرا می‌کند.

## خروجی‌ها

- `runs.csv`: نتیجه نهایی تمام اجراها، بدون نمونه‌برداری.
- `convergence.csv`: منحنی همگرایی step-sampled؛ حداکثر ۴۱ نقطه در هر اجرا.
- `summary.csv`: آمار توصیفی هر الگوریتم/تابع.
- `analytics.json`: Friedman، Kendall's W، Wilcoxon زوجی، Holm، اندازه اثر و CI.
- `analysis_report.md`: گزارش قابل مطالعه.
- `reproduction_manifest.json`: تعداد اجراها/NFE مورد انتظار و واقعی، Provider و تحلیل.
- `provenance.json`: SHA-256/Merkle provenance برای فایل‌های خروجی.
- `parts/`: قطعه‌های کامل‌شده برای resume و ممیزی.

## الگوریتم‌ها و وضعیت اعتبارسنجی

مجموعه مقاله شامل HSO، BPBO، GFA، KLA، xSCMA-ES، COVIDOA، DMOA، TS، WOA، GWO، SO، HO، MSA، POA و PySOA است. برچسب‌های ناسازگار CMA-SE/CMS-ES/CMA-ES در مقاله با ارجاع [9] به xSCMA-ES نگاشت شده‌اند؛ این نام‌گذاری و پیاده‌سازی همچنان نیازمند parity نهایی با کد نویسندگان است.

این workflow **بازاجرایی محاسباتی با پیاده‌سازی‌های MORP** است، نه گواهی برابری با MATLAB نویسندگان. وضعیت parity هر الگوریتم در `experiment_config.json` و گزارش نگهداری می‌شود.

## Provider چیست؟

OPFUNU-core یک کتابخانه مستقل برای توابع Benchmark CEC است، نه برنامه‌ای جداگانه. کد آن داخل MORP ZIP قرار نمی‌گیرد و به‌دلیل مجوز GPL-3.0-only باید جداگانه و با اطلاع کاربر نصب شود. راه‌انداز One-click MORP نصب آن را در محیط خصوصی `.venv` پیشنهاد و انجام می‌دهد. اگر نصب رد شود یا اینترنت در دسترس نباشد، MORP باز می‌شود اما اجرای CEC در preflight متوقف می‌شود؛ Classical مستقل از Provider است.

## محدودیت‌های علمی که عمداً پنهان نشده‌اند

- CEC provider integration audit، جایگزین تطبیق نقطه‌به‌نقطه با C/C++/MATLAB رسمی نیست.
- در CEC 2019، این workflow از بعد و حدود رسمی هر تابع استفاده می‌کند؛ این با Table 3 مقاله PySOA برای F1–F3 متفاوت است.
- جدول Classical مقاله چند ناسازگاری دارد: F6 بازه مبهم، F8 مقدار بهینه ناسازگار با فرمول متداول Schwefel 2.26، F13 و چند تابع ثابت‌بعد دارای تفاوت در حدود/مقادیر بهینه با منابع مرجع. MORP متن مقاله را بی‌صدا اصلاح نمی‌کند.
- برای F19 مقاله بازه [1,3] و مقدار بهینه Hartmann 3D را هم‌زمان گزارش می‌کند؛ مقدار بهینه متداول در [0,1]^3 است و داخل بازه چاپ‌شده مقاله قرار نمی‌گیرد. نتایج این تابع باید با احتیاط و با ثبت این اختلاف تفسیر شوند.
- Friedman به‌ازای هر تابع و فقط روی seedهای مشترک اجرا می‌شود؛ Kendall's W اندازه اثر کلی است. Wilcoxon روی داده‌های زوجی seed-matched انجام و p-valueها با Holm درون هر تابع اصلاح می‌شوند.
- هیچ تغییری در فرمول یا Initial Population الگوریتم PySOA در این مرحله اعمال نشده است.
