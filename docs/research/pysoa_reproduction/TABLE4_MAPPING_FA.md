# تطبیق Table 4 مقاله PySOA با پارامترهای MORP

این فایل تفاوت بین «پارامترهای صریحاً قابل تنظیم»، «پارامترهای داخلی/پویا» و «ابهام‌های حل‌نشده» را ثبت می‌کند. صرف ثبت مقدار در این جدول به معنی تأیید parity با کد MATLAB نویسنده نیست.

| الگوریتم | تنظیمات Table 4 در مقاله | آنچه Runner اعمال می‌کند | وضعیت |
|---|---|---|---|
| GWO | a: 2 تا 0 خطی | در الگوریتم به‌صورت خطی بر اساس NFE | منطبق در سطح schedule |
| WOA | a1: 2 تا 0؛ a2: -1 تا -2؛ b=1 | spiral_constant=1؛ a2_start=-1؛ a2_end=-2؛ a1 خطی | schedule صریح شد |
| SO | Q و Temp در [0,1]؛ نسبت نر/ماده 0.3 تا 0.7؛ E در [-1,1] | male_ratio=0.5؛ Q/Temp/E داخل الگوریتم تولید می‌شوند | انتخاب 0.5 یک انتخاب در بازه مقاله است |
| BPBO | Pi=0.7 | finding_probability=0.7 | منطبق در پارامتر قابل تنظیم |
| HSO | alpha=3؛ T0=10000؛ cooling=0.995؛ mutation rates/steps مشخص | همه مقادیر Table 4 صریحاً ست می‌شوند | منطبق در پارامترهای جدول |
| GFA | m=50؛ Smin=5؛ Smax=50؛ Amax وابسته به bounds؛ Amin=e^-4 | sparks_per_firework=50؛ مدل فعلی از مقاله Gyro Fireworks 2024 استفاده می‌کند | **ناهمخوانی variant**؛ baseline قطعی نیست |
| COVIDOA | MR=0.1؛ Np=2؛ Shn=1 | همه سه مقدار صریحاً ست می‌شوند | فرمول‌های recombination هنوز MATLAB parity ندارند |
| DMOA | Nb=3؛ Nalpha=population-Nb | babysitters=3؛ peep=2 مقدار پیش‌فرض چون در جدول نیست | بخشی از تنظیمات صریح |
| TS | ns=3؛ SN=10؛ G=0.1 | هر سه مقدار صریحاً ست می‌شوند | منطبق در پارامترهای قابل تنظیم |
| KLA | نسبت‌های پویا و وابسته به fitness/bounds | در الگوریتم محاسبه می‌شوند | پیاده‌سازی معادلات/کد نویسنده هنوز نیازمند تطبیق است |
| HO | Tp خطی 1 تا 0؛ alpha تصادفی؛ beta=1.5؛ Levy | temperature_schedule=linear؛ levy_beta=1.5 | با Table 4 schedule فعال؛ با author MATLAB exponential تفاوت دارد |
| MSA | A=1؛ p=0.5؛ Pc=0.2؛ rho=6؛ Pf خطی 0.5 تا 0؛ F خطی 0 تا 1؛ Vs نزدیک 0/1 | archive=1؛ p=.5؛ Pc=.2؛ rho=6؛ Pf schedule؛ recycling_schedule=linear | مطابق توصیف Table 4؛ notation/vector ambiguity باقی است |
| POA | Exploration coefficient تصادفی 1 تا 2؛ exploitation خطی .2 تا 0 | I از {1,2}؛ coefficient .2 تا 0 | منطبق با توصیف جدول |
| xSCMA-ES | mu وابسته به population؛ sigma وابسته به bounds | mu=15 برای N=30؛ sigma0=.3×mean(ub-lb) | **فرض صریح** برای sigma؛ معادلات کامل و کد نویسنده هنوز parity نشده |
| PySOA | rho، IR، S، H و Temp به‌صورت پویا/محدود | Original MATLAB-derived equations؛ uniform random initialization؛ max_distance=100 | Initialization اصلی دست‌نخورده؛ RNG دقیق MATLAB متفاوت |

## نتیجه برای آزمایش

- Runner اکنون پارامترهای قابل تنظیم Table 4 را صریحاً اعمال و در `experiment_config.json` ثبت می‌کند.
- مواردی که پارامترهای جدول مستقیماً به constructor تبدیل نمی‌شوند، به‌صورت internal/dynamic یا assumption مشخص شده‌اند.
- GFA، KLA، DMOA، COVIDOA و xSCMA-ES همچنان به تطبیق معادلات/کد مرجع نیاز دارند.
- بنابراین Full run یک بازاجرای کنترل‌شده از پیاده‌سازی‌های MORP با تنظیمات Table 4 تا حد ممکن است؛ هنوز نباید آن را exact author-code reproduction یا replication کامل مقاله نامید.
