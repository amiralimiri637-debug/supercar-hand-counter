# شمارش انگشت با نمایش سوپراسپرت‌ها | Supercar Hand Counter

<p align="center">
  <img src="docs/preview.jpg" width="760" alt="پیش‌نمایش پروژه">
</p>

<p align="center">
  <b>دستت را جلوی وبکم نشان بده؛ به تعداد انگشت‌های بالا آمده، یک سوپراسپرت واقعی ظاهر می‌شود.</b><br>
  با دو دست تا ۱۰ انگشت، و اگر مشت بزنی... یک ماشین مخفی سر جایش است.
</p>

<p align="center">
  <a href="README.md">English version</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.9%2B-blue" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="License">
  <img src="https://img.shields.io/badge/OpenCV-4.x-red" alt="OpenCV">
  <img src="https://img.shields.io/badge/MediaPipe-Hand%20Landmarker-orange" alt="MediaPipe">
  <img src="https://img.shields.io/badge/works%20offline-yes-success" alt="Offline">
</p>

## معرفی

یک پروژه کوچک و سرگرم‌کننده پردازش تصویر: مدل Hand Landmarker گوگل ۲۱ نقطه دستت را پیدا می‌کند، الگوریتم زاویه مفصلی تعداد انگشت‌های بالا آمده را می‌شمارد و یک گالری مینیمال با افکت محو شدن، سوپراسپرت واقعی را به تعداد انگشت‌ها (۱ تا ۱۰) عوض می‌کند. برای حالت مشت هم یک ایستر اگ مخفی گذاشته‌ایم.

## امکانات

- شمارش ۰ تا ۱۰ انگشت (دو دست همزمان) با مدل Hand Landmarker گوگل
- ۱۰ عکس واقعی سوپراسپرت + یک ماشین مخفی برای حالت مشت
- گالری مینیمال با کارت سفید، گوشه گرد و سایه ملایم
- اسکلت دست روی تصویر وبکم با نوک انگشت‌های نارنجی
- نمایش زنده FPS و تعداد انگشت
- پایدارساز عدد (بدون پرش و لرزش ماشین‌ها)
- افکت محو شدن هنگام تعویض ماشین‌ها
- ذخیره عکس لحظه با یک کلید
- کاملاً آفلاین: مدل دست داخل پروژه است
- رابط فارسی با فونت وزیرمتن و موتور Raqm

## جدول ماشین‌ها

| انگشت | ماشین |
|-------|-------|
| ۱ | لامبورگینی آونتادور (زرد) |
| ۲ | فراری (قرمز) |
| ۳ | بوگاتی شیرون (آبی) |
| ۴ | مک‌لارن 720S (نارنجی) |
| ۵ | پورشه 911 کررا (سفید) |
| ۶ | آستون مارتین (سبز) |
| ۷ | آئودی R8 (خاکستری) |
| ۸ | مرسدس AMG GT (نقره‌ای) |
| ۹ | نیسان GT-R (آبی) |
| ۱۰ | کونینگ‌سیگ (مشکی) |
| ۰ (مشت) | لامبورگینی وننو — ایستر اگ مخفی |

## نصب

پایتون 3.9 به بالا (64 بیتی) لازم است.

```bash
# ۱) دریافت پروژه
git clone https://github.com/amiralimiri637-debug/supercar-hand-counter.git
cd supercar-hand-counter

# ۲) ساخت محیط مجازی (توصیه می‌شود)
python -m venv venv
# ویندوز:
venv\Scripts\activate
# لینوکس/مک:
source venv/bin/activate

# ۳) نصب کتابخانه‌ها
pip install -r requirements.txt
```

## اجرا

```bash
python supercar_counter.py
```

پنجره برنامه 1280x720 است: سمت چپ تصویر آینه‌ای دوربین با اسکلت دست، سمت راست گالری ماشین‌ها.

| کلید | کار |
|------|-----|
| `S` | ذخیره عکس لحظه در پوشه `captures/` |
| `Q` / `ESC` | خروج |

اجرای روی دوربین دیگر یا فایل ویدیو:

```bash
python supercar_counter.py --source 1
python supercar_counter.py --source my_video.mp4
```

## نحوه کار (خلاصه فنی)

مدل `hand_landmarker.task` برای هر دست ۲۱ نقطه برمی‌گرداند. برای چهار انگشت اشاره تا کوچک، زاویه مفصل میانی (PIP) بین بند پایه و نوک محاسبه می‌شود؛ زاویه نزدیک ۱۸۰ درجه یعنی انگشت صاف است. برای شست، فاصله نوک از پایه انگشت کوچک با فاصله مفصل‌های عقب‌تر مقایسه می‌شود. هر دو روش نسبت به چرخش دست مقاوم‌اند. یک پایدارساز وضعیت، عدد جدید را فقط بعد از چند فریم تکرار می‌پذیرد تا ماشین‌ها بی‌دلیل جابجا نشوند.

## ساختار پروژه

```
supercar-hand-counter/
├── supercar_counter.py       برنامه اصلی
├── requirements.txt
├── LICENSE
├── docs/
│   └── preview.jpg           تصویر پیش‌نمایش همین راهنما
└── assets/
    ├── models/hand_landmarker.task   مدل آفلاین تشخیص دست
    ├── fonts/                        فونت وزیرمتن (Regular + Bold)
    └── cars/                         car_1.jpg تا car_10.jpg و secret.jpg
```

## عیب‌یابی

| مشکل | راه‌حل |
|------|--------|
| `ModuleNotFoundError: No module named 'cv2'` | با همان پایتونی که برنامه را اجرا می‌کنی `python -m pip install -r requirements.txt` بزن |
| دوربین باز نمی‌شود | برنامه‌های دیگر که دوربین را اشغال کرده‌اند را ببند یا `--source 1` را امتحان کن |
| دست تشخیص داده نمی‌شود | فاصله ۳۰ تا ۸۰ سانتی‌متر، نور کافی و کف دست کامل در کادر |
| تعداد انگشت اشتباه | انگشت‌ها را باز و جدا نشان بده؛ انگشت‌های چسبیده ممکن است اشتباه شمرده شوند |
| متن فارسی مربعی است | پوشه `assets/fonts` حتماً کنار برنامه بماند |

## کار روی پروژه از کامپیوتر خودت

ریپو در [github.com/amiralimiri637-debug/supercar-hand-counter](https://github.com/amiralimiri637-debug/supercar-hand-counter) قرار دارد. برای تغییر دادن:

```bash
git clone https://github.com/amiralimiri637-debug/supercar-hand-counter.git
cd supercar-hand-counter
# ... فایل‌ها را ویرایش کن ...
git add .
git commit -m "تغییراتت را توضیح بده"
git push
```

کارهایی که به دیده شدن ریپو کمک می‌کند (همه اختیاری‌اند، هیچ‌کدام تبلیغ دروغین نیست):

1. در بخش About ریپو این Topicها را اضافه کن: `python` `opencv` `mediapipe` `computer-vision` `hand-tracking` `finger-counter`
2. یک GIF کوتاه ۱۵ تا ۳۰ ثانیه‌ای از تعویض ماشین‌ها ضبط کن، به اسم `docs/demo.gif` بگذار و تصویر بالای این راهنما را با آن عوض کن.
3. در Settings ریپو، تصویر `docs/preview.jpg` را به عنوان Social preview آپلود کن.

## ایده‌های توسعه

- صدای موتور هنگام ظاهر شدن ماشین
- حالت سلفی: ماشین پشت سرت پارک شود
- چالش دو نفره: چه کسی سریع‌تر می‌شمارد
- نسخه وب با MediaPipe Tasks JS

## مشارکت

پول‌ریکواست خوش آمد! برای تغییرات بزرگ لطفاً اول Issue باز کنید.

## منابع و لایسنس‌ها

- کد پروژه: MIT (فایل [LICENSE](LICENSE))
- مدل تشخیص دست `hand_landmarker.task`: ساخت گوگل (MediaPipe)، لایسنس Apache 2.0
- فونت وزیرمتن: لایسنس SIL Open Font 1.1
- عکس ماشین‌ها: از سایت‌های عمومی خبری خودرو (MotorTrend، Car and Driver، duPont Registry) جمع‌آوری شده‌اند؛ تمام حقوق متعلق به صاحبان آن‌هاست و فقط برای هدف نمایش و آموزش در پروژه قرار گرفته‌اند. قبل از هر استفاده تجاری، آن‌ها را با عکس‌های خودت جایگزین کن.

## لایسنس

[MIT](LICENSE)
