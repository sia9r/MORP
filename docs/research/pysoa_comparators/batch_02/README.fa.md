# Batch 02 — پنج الگوریتم مقایسه‌ای PySOA

**بستر:** MORP 1.3.0  
**الگوریتم‌ها:** HO، MSA، POA، GFA، KLA  
**وضعیت:** در Registry ثبت شده‌اند؛ تست قرارداد اجرایی و NFE موفق؛ MATLAB parity هنوز انجام نشده است.

## ۱. HO — Hippopotamus Optimization
- مقاله: Amiri et al. (2024), Scientific Reports, DOI: `10.1038/s41598-024-54910-3`.
- کد نویسنده: https://github.com/inimakhan/HO (فایل `HO.m`).
- پیاده‌سازی MORP: ترجمه مستقل ساختار سه‌مرحله‌ای کد نویسنده؛ فایل MATLAB در بسته توزیع نمی‌شود.
- مراحل: موقعیت گله/رودخانه، دفاع در برابر شکارچی، فرار محلی.
- پارامتر Table 4 مقاله PySOA: `Tp: 1 -> 0`, `alpha: U(0,1)`, `beta=1.5`, `RL` از Lévy.
- اختلاف: Table 4 کاهش خطی Tp را می‌گوید؛ کد نویسنده و مقاله HO از `T=exp(-t/MaxIter)` استفاده می‌کنند. پیاده‌سازی فعلی از کد نویسنده پیروی می‌کند.
- وضعیت: منبع MATLAB بررسی شده؛ parity عددی MATLAB/Python باقی است.

## ۲. MSA — Mantis Search Algorithm
> این الگوریتم Mantis Search Algorithm است؛ با Moth Search Algorithm یا Mantis Shrimp Optimization اشتباه نشود.
- مقاله اصلی: Abdel-Basset et al. (2023), Computer Methods in Applied Mechanics and Engineering, DOI: `10.1016/j.cma.2023.116200`.
- کد نویسنده: https://www.mathworks.com/matlabcentral/fileexchange/131833-mantis-search-algorithm-msa و https://github.com/redamohamed8/Mantis-Search-Algorithm-MSA-
- منبع کمکی برای بازخوانی معادلات اصلی: مقاله IMSA (2026) که الگوریتم پایه را در بخش ۲ بازگو می‌کند: https://pmc.ncbi.nlm.nih.gov/articles/PMC12938541/
- پیاده‌سازی MORP: مستقل و equation-based؛ آرشیو MATLAB نویسنده مستقیماً پورت نشده و در بسته توزیع نمی‌شود.
- سه مرحله: search (pursuer/ambush)، attack، sexual cannibalism.
- پارامتر Table 4: `A=1`, `p=0.5`, `Pc=0.2`, `rho=6`, `Pf: 0.5 -> 0`, `F: 0 -> 1`, `Vs` نزدیک ۰ و ۱.
- اختلاف: مقاله اصلی فرمول چرخه‌ای `F=(t mod (T/P))/(T/P)` را می‌دهد، اما Table 4 مقاله PySOA آن را خطی توصیف می‌کند. پیاده‌سازی فعلی از فرمول اصلی استفاده می‌کند. برخی نمادهای برداری/اسکالر نیز در بازنویسی معادلات ابهام دارند.
- وضعیت: کد مستقل مبتنی بر معادلات؛ parity با MATLAB نویسنده باقی است.

## ۳. POA — Pelican Optimization Algorithm
- مقاله اصلی: Trojovský & Dehghani (2022), Sensors 22(3), 855, DOI: `10.3390/s22030855`.
- معادلات: https://www.mdpi.com/1424-8220/22/3/855.
- کد MATLAB Central: https://www.mathworks.com/matlabcentral/fileexchange/106680-pelican-optimization-algorithm-a-novel-nature-inspired
- پیاده‌سازی MORP: مستقل بر اساس معادلات دو فاز مقاله.
- مراحل: حرکت به سمت شکار (exploration) و winging on the water surface (exploitation).
- پارامتر Table 4: `I` تصادفی از {1,2}; ضریب exploitation خطی از `0.2` به `0`.
- اختلاف: مقاله اصلی POA از ضریب ثابت `R=0.2` استفاده می‌کند؛ کد MORP برای بازسازی تنظیمات جدول PySOA از برنامه کاهشی 0.2 به 0 پیروی می‌کند.
- وضعیت: معادلات پیاده‌سازی شده؛ MATLAB parity باقی است.

## ۴. GFA — Gyro Fireworks Algorithm
- مقاله: Wang (2024), AIP Advances 14, 085210, DOI: `10.1063/5.0213886`.
- متن مقاله: https://www.researchgate.net/publication/382912213_Gyro_fireworks_algorithm_A_new_metaheuristic_algorithm
- مجوز مقاله: CC BY 4.0.
- پیاده‌سازی MORP: مستقل و paper-derived؛ چهار مرحله expanding spiral، collision pop-off، collision aggregation، shrinking spiral.
- پارامترهای مقاله GFA: `alpha=10`, `beta=1.5`, `u=0.5`, `tau=100`; `phi=1.1`; probabilities `p1=0.3`, `p2=0.6`, `p3=0.2`.
- پارامترهای Table 4 مقاله PySOA: `m=50`, `Smin=5`, `Smax=50`, `Amax` وابسته به حدود جست‌وجو، `Amin=e^-4`.
- اختلاف بحرانی: این دو مجموعه پارامتر با یکدیگر تطبیق ندارند. پیاده‌سازی فعلی معادلات مقاله GFA سال ۲۰۲۴ را دنبال می‌کند؛ بازسازی دقیق رقیب مورد استفاده نویسندگان PySOA تا زمان روشن‌شدن این ناسازگاری قطعی نیست.
- وضعیت: paper-derived؛ parity با کد MATLAB و شناسایی دقیق variant مقاله PySOA باقی است.

## ۵. KLA — Kirchhoff's Law Algorithm
- مقاله: Ghasemi et al. (2025), Artificial Intelligence Review, DOI: `10.1007/s10462-025-11289-5`.
- کد نویسنده/فهرست الگوریتم‌ها: https://nimakhodadadi.com/algorithms-%2B-codes
- KLA از قانون جریان کیرشهف (KCL) و مقاومت‌های وابسته به تابع هدف استفاده می‌کند.
- پارامتر Table 4 مقاله PySOA: نسبت‌های اختلاف هزینه پویا در `[-1,1]`، نسبت‌های مقیاس توان معمولاً در `(0,2]` و جهت نهایی برابر جمع جریان‌ها.
- پیاده‌سازی MORP: مستقل و paper-derived، با سه شاخه تصادفی برای هر گره. به‌دلیل OCR نامطمئن در متن برخی معادلات، تفسیر مقاومت/جریان به‌صراحت در metadata درج شده است.
- وضعیت: candidate؛ پیش از استفاده به‌عنوان baseline قطعی باید با `KLA.m` نویسنده مقایسه شود.

## پروتکل مشترک MORP
- جمعیت مقاله PySOA برابر ۳۰ است؛ تنظیم جمعیت از آزمایش دریافت می‌شود.
- بودجه NFE دقیقاً کنترل می‌شود؛ اگر بودجه در میانه یک فاز تمام شود، اجرا در همان نقطه متوقف می‌شود.
- همه الگوریتم‌ها حدود متغیرها را رعایت می‌کنند و seed مستقل دریافت می‌کنند.
- تست‌های Batch 02، Sphere با بعد ۵، جمعیت ۱۰ و `max_evals=137` را اجرا می‌کنند.
- تست قرارداد اجرایی به معنی بازتولید عددی نتایج مقاله یا MATLAB parity نیست.

## گام اعتبارسنجی بعدی
برای هر پنج الگوریتم، نسخه دقیق کد MATLAB/نویسنده و مجوز باید تثبیت شود؛ سپس ورودی‌های یکسان، seed، initial population، مرزها و بودجه ارزیابی به MATLAB و Python داده شود و مسیر Fitness/position در هر مرحله مقایسه گردد.
