# Batch 03 — سه الگوریتم نهایی مقایسه‌ای مقاله PySOA

**نسخه بستر:** MORP 1.4.0  
**موارد:** TS، COVIDOA، xSCMA-ES

## ۱. TS — Transit Search
- مقاله: Mirrashid & Naderpour (2022), *Results in Control and Optimization* 7, 100127. DOI: `10.1016/j.rico.2022.100127`.
- مخزن Python نویسنده: https://github.com/M-Mirrashid/Transit-Search-Optimization-Algorithm
- MATLAB Central: https://www.mathworks.com/matlabcentral/fileexchange/112600-transit-search-optimization-algorithm-2022-matlab-codes
- Table 4 مقاله PySOA: `ns=3`, `SN=10`, `G=0.1`.
- مراحل: Galaxy، Transit، Planet، Neighbor و Exploitation.
- پیاده‌سازی MORP مستقل و paper-derived است. مخزن Python نویسنده فایل RAR دارد؛ بایت‌های آرشیو در این ساخت بررسی نشده‌اند. کد MATLAB نیز در بسته توزیع نمی‌شود.
- وضعیت: `paper-derived; parity pending`. پارامتر G در MORP برای مقیاس فاز exploitation استفاده شده و باید با کد نویسنده تطبیق شود.

## ۲. COVIDOA — Coronavirus Disease Optimization Algorithm
- مقاله: Khalid, Hosny & Mirjalili (2022), *Neural Computing and Applications* 34, 22465–22492. DOI: `10.1007/s00521-022-07639-x`.
- MATLAB Central: https://www.mathworks.com/matlabcentral/fileexchange/118775-coronavirus-disease-optimization-algorithm-covidoa
- Table 4: `MR=0.1`, `Np=2`, `Shn=1`.
- مراحل: +1 frameshifting، ترکیب پروتئین‌ها، جهش و جایگزینی حریصانه والد.
- پیاده‌سازی MORP مستقل و paper-derived است؛ فایل MATLAB نویسنده پورت یا توزیع نشده. جزئیات دقیق crossover باید با `COVIDOA.m` تطبیق شود؛ نسخه فعلی crossover یکنواخت مختصاتی را به‌عنوان تفسیر عملیاتی به کار می‌برد.
- وضعیت: `paper-derived; parity pending`.

## ۳. xSCMA-ES — Exponential-based Simplified CMA-ES
- مرجع: Karmakar, Kumar, Mallipeddi & Lee (2023), *Swarm and Evolutionary Computation* 79, 101296. DOI: `10.1016/j.swevo.2023.101296`.
- صفحه ناشر: https://www.sciencedirect.com/science/article/pii/S221065022300069X
- مرجع شماره ۹ مقاله PySOA همین مقاله است؛ رقیب موردنظر vanilla CMA-ES نیست. عنوان Table 4 با برچسب `CMA-SE` و جدول‌های دیگر با `CMS-ES`/`CMS-CS`/`CMA-ES` ناسازگارند.
- ایده اصلی: به‌روزرسانی مستقیم ماتریس mutation `M` با تقریب نمایی مرتبه اول و Heaviside gating، به‌جای decomposition ماتریس covariance.
- معادلات کامل و ضرایب به‌روزرسانی از متن ناشر در این نشست قابل دسترسی نبودند. کد MORP بازسازی ساختاری موقت است و نباید به‌عنوان پیاده‌سازی دقیق نویسنده یا baseline نهایی مقاله استفاده شود تا وقتی متن کامل/کد نویسنده دریافت و تطبیق شود.
- وضعیت: `provisional; exact equation verification required`.

## قرارداد مشترک و تست‌ها
- هر سه از `ObjectiveEvaluator` استفاده می‌کنند و NFE دقیق را رعایت می‌کنند.
- ۴ تست اختصاصی Batch 03 موفق؛ کل تست‌های Python پروژه ۴۶۵/۴۶۵ موفق.
- Release Audit: ۵۹۷/۵۹۷ بررسی موفق، ۲۹ الگوریتم و ۱۷ Benchmark داخلی.
- اجرای ۱۵٬۰۰۰ NFE برای TS، COVIDOA، xSCMA-ES و PySOA روی Sphere، بعد ۳۰ انجام شد؛ این تست قرارداد اجراست، نه بازتولید مقاله.
- عبور از تست runtime و NFE اثبات تطبیق ریاضی با MATLAB نیست.
