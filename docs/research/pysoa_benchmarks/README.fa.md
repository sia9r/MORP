# آماده‌سازی سه مجموعه Benchmark مقاله PySOA

**نسخه بستر:** MORP 1.6.0 (پس از این تغییرات)  
**مبنای مقاله:** Diab et al. (2026), *PySOA: a novel bio-inspired python snake optimization algorithm*, Cluster Computing 29:274, DOI `10.1007/s10586-026-05958-5`.

## نکته نام‌گذاری

مقاله PySOA سه گروه آزمایش دارد، اما فقط دو مورد از آن‌ها مجموعه CEC هستند:

1. ۲۳ تابع کلاسیک (Appendix A, Tables 19–21)
2. CEC 2017 — ۲۹ تابع
3. CEC 2019 — ده تابع چالش 100-Digit

در MORP این سه گروه به‌عنوان سه Benchmark Suite مستقل نگهداری می‌شوند.

## ۱. Classical — ۲۳ تابع

توابع در `src/metaheuristic_lab/benchmarks/pysoa_classical.py` پیاده‌سازی شده‌اند و با نام‌های `PySOA-F01` تا `PySOA-F23` در Registry پژوهشی قابل انتخاب‌اند. برای نمایش آن‌ها در کاتالوگ API از `GET /api/v1/benchmarks?include_pysoa_classical=true` استفاده کن؛ اجرای Batch Experiment این suite را به‌صورت خودکار در Registry جست‌وجو می‌کند. کاتالوگ کلاسیک قبلی MORP (۱۷ تابع) تغییر یا جایگزین نشده است.

| ID | نام تابع مقاله | بعد ثابت | بازه گزارش‌شده |
|---|---|---:|---|
| F1 | Sphere | 30 | [-100,100] |
| F2 | Schwefel 2.22 | 30 | [-10,10] |
| F3 | Schwefel 1.2 | 30 | [-100,100] |
| F4 | Schwefel 2.21 | 30 | [-100,100] |
| F5 | Rosenbrock | 30 | [-30,30] |
| F6 | Step | 30 | [-100,0]؛ جدول مقاله به‌صورت `[-100,00]` چاپ شده و باید با فایل اصلی نویسندگان روشن شود |
| F7 | Quartic with noise | 30 | [-1.28,1.28] |
| F8 | Schwefel 2.26 | 30 | [-500,500] |
| F9 | Rastrigin | 30 | [-5.12,5.12] |
| F10 | Ackley | 30 | [-32,32] |
| F11 | Griewank | 30 | [-600,600] |
| F12 | Penalized 1 | 30 | [-50,50] |
| F13 | Penalized 2 | 30 | [-100,100] |
| F14 | Shekel's Foxholes | 2 | [-65,65] |
| F15 | Kowalik | 4 | [-5,5] |
| F16 | Six-Hump Camel | 2 | [-5,5] |
| F17 | Branin | 2 | [-5,5] |
| F18 | Goldstein-Price | 2 | [-2,2] |
| F19 | Hartmann 3D | 3 | [1,3] |
| F20 | Hartmann 6D | 6 | [0,1] |
| F21 | Shekel 5 | 4 | [0,10] |
| F22 | Shekel 7 | 4 | [0,10] |
| F23 | Shekel 10 | 4 | [0,10] |

### اختلاف‌های نیازمند تأیید

- F7 طبق مقاله شامل نویز `random[0,1)` است. MORP برای آن مولد نویز مستقل و seedدار دارد؛ در Batch Runner برای هر run stream جداگانه ساخته می‌شود و همان stream برای الگوریتم‌های همان run-index بازاستفاده می‌شود (common random numbers). این پروتکل باید در گزارش نتایج صریح نوشته شود.
- مقدار بهینه گزارش‌شده F8 در Table 20 مقاله `-5.66E+03` است، اما فرمول چاپ‌شده و تابع متداول Schwefel 2.26 برای D=30 به مقدار دیگری می‌رسند. تا بررسی کد/منبع نویسندگان، مقدار جدول مقاله صرفاً به‌عنوان مقدار گزارش‌شده نگهداری می‌شود و نباید معیار قبولی مستقل باشد.
- مقدار گزارش‌شده F15 و برخی فرمول/ثابت‌های توابع ثابت‌بعد باید با منابع مرجع کلاسیک و فایل‌های مکمل مقاله تطبیق داده شوند. حضور تابع در Registry به معنی تأیید عددی کامل آن نیست.
- بعضی توابع ثابت‌بعد (F14–F23) از ثابت‌های canonical شناخته‌شده استفاده می‌کنند؛ هر اختلاف با نسخه‌ای که نویسندگان PySOA واقعاً اجرا کرده‌اند باید در manifest آزمایش ثبت شود.

## ۲. CEC 2017 — ۲۹ تابع

- Suite موردنظر مقاله، نسخه **single-objective bound-constrained real-parameter** است.
- ابعاد آزمایش مقاله: 10، 30، 50 و 100.
- بازه: `[-100,100]`.
- مجموعه نهایی: F1 و F3 تا F30؛ F2 در نسخه نهایی رسمی حذف شده است، بنابراین ۲۹ تابع باقی می‌ماند.
- منبع رسمی: Awad et al., *Problem Definitions and Evaluation Criteria for the CEC 2017 Special Session and Competition on Single Objective Bound Constrained Real-Parameter Numerical Optimization*.
- مخزن مرجع کد و داده: https://github.com/P-N-Suganthan/CEC2017-BoundContrained
- صفحه سازمان‌دهنده و تفکیک Trackها: https://sites.google.com/view/suganthan-p-n/cec-benchmark/cec17-special-session

**اشکال ارجاع مقاله PySOA:** ارجاع [86] مقاله به گزارش Track مقید CEC 2017 اشاره دارد، درحالی‌که متن آزمایش، ۲۹ تابع bound-constrained را توصیف می‌کند. MORP برای تعریف هویت مجموعه از گزارش و مخزن رسمی bound-constrained استفاده می‌کند و این اختلاف را پنهان نمی‌کند.

آداپتر MORP، F2 را از خروجی عمومی CEC 2017 حذف می‌کند. آزمون provider metadata به‌تنهایی جایگزین تطبیق point-by-point با C/C++/MATLAB رسمی و فایل‌های shift/rotation/shuffle نیست.

## ۳. CEC 2019 — 100-Digit Challenge

مقاله PySOA این مجموعه را با عنوان CEC 2019 و ۱۰ تابع معرفی می‌کند. اما جدول ۳ مقاله برای تمام توابع D=10 و بازه `[-100,100]` گزارش می‌کند. این با گزارش فنی رسمی 100-Digit Challenge سازگار نیست.

| تابع | بعد رسمی | بازه رسمی | f* |
|---|---:|---:|---:|
| F1 — Storn's Chebyshev Polynomial Fitting | 9 | [-8192,8192] | 1 |
| F2 — Inverse Hilbert Matrix | 16 | [-16384,16384] | 1 |
| F3 — Lennard-Jones Minimum Energy Cluster | 18 | [-4,4] | 1 |
| F4 — Rastrigin | 10 | [-100,100] | 1 |
| F5 — Griewank | 10 | [-100,100] | 1 |
| F6 — Weierstrass | 10 | [-100,100] | 1 |
| F7 — Modified Schwefel | 10 | [-100,100] | 1 |
| F8 — Expanded Schaffer F6 | 10 | [-100,100] | 1 |
| F9 — Happy Cat | 10 | [-100,100] | 1 |
| F10 — Ackley | 10 | [-100,100] | 1 |

منبع رسمی: Price, Awad, Ali & Suganthan, *Problem Definitions and Evaluation Criteria for the 100-Digit Challenge Special Session and Competition on Single Objective Numerical Optimization*, Technical Report, November 2018. نسخه در دسترس: https://dfzljdn9uc3pi.cloudfront.net/2025/cs-2671/1/CEC2019.pdf

**سیاست بازتولید:** MORP دو پروتکل را از هم جدا می‌کند:

1. `paper-reported`: مقادیر Table 3 مقاله PySOA را عیناً ثبت می‌کند؛ برای F1–F3 با ابعاد/بازه رسمی ناسازگار است و نباید به‌عنوان اجرای استاندارد CEC 2019 برچسب بخورد.
2. `official-100-digit`: بعد و بازه رسمی هر تابع را استفاده می‌کند؛ این پروتکل برای ارزیابی استاندارد CEC 2019 است، اما بازتولید عین Table 8 مقاله PySOA نیست.

در این نسخه، loader رسمی CEC 2019 هر تابع را با بعد مخصوص خودش بارگذاری می‌کند. این رفتار جایگزین ارسال یک بعد مشترک برای همه توابع شده است.

## تنظیمات آزمایش مقاله

برای Classical و CEC 2017، مقاله گزارش می‌کند:
- Population size = 30
- Iterations = 500
- NFE = 15,000
- Independent runs = 30

برای CEC 2019 مقاله نیز ۳۰ اجرا و ۵۰۰ iteration را گزارش می‌کند؛ اما گزارش فنی خود مسابقه 100-Digit Challenge پروتکل متفاوتی دارد: ۵۰ run و امتیاز میانگین تعداد ارقام صحیح در ۲۵ run برتر، بدون محدودیت MaxFES ثابت. این دو پروتکل باید جداگانه گزارش شوند.

## وضعیت اعتبارسنجی در این نسخه

- ۲۳ تابع کلاسیک: در Registry پژوهشی؛ آزمون finite/bounds/known formula smoke tests انجام شده؛ formula-to-source parity کامل هنوز لازم است.
- CEC 2017: adapter و function-ID policy اصلاح شده؛ آزمون provider واقعی و official reference-vector parity نیازمند نصب `morp[cec]` و اجرای audit است.
- CEC 2019: per-function dimension/bounds protocol اضافه شده؛ provider واقعی و reference parity هنوز اجرا نشده است.
- Provider اختیاری OPFUNU-core دارای GPL-3.0-only است و داخل MORP کپی/باندل نمی‌شود.

برای نصب Provider:

```bash
python -m pip install -e ".[cec]"
python -m morp.cec_audit --years 2017,2019 --dimension 10
```

برای CEC 2017 باید audit را جداگانه برای D=10,30,50,100 اجرا کرد. CEC 2019 از ابعاد اختصاصی هر تابع استفاده می‌کند و نباید با `--dimension 10` به‌صورت یکسان برای هر ده تابع تحمیل شود.
