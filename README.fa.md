# MetaScope

**اطلاعات پنهان فایل‌هایتان را کشف کنید!**

MetaScope یک نرم‌افزار دسکتاپ ویندوز برای مشاهده، بررسی و مدیریت متادیتای فایل‌ها در قالب‌های مختلف است. این برنامه با رابط کاربری ساده و کاربردی، امکان بررسی اطلاعات داخلی فایل‌ها را بدون نیاز به ابزارهای خط فرمان فراهم می‌کند.

## تصاویر محیط برنامه

### پنجره اصلی MetaScope

![پنجره اصلی MetaScope](assets/screenshots/Main%20Window.png)

### نمایش متادیتای فایل Excel

![نمایش متادیتای فایل Excel در MetaScope](assets/screenshots/Excel%20Metadata.png)

## امکانات

- مشاهده و بررسی متادیتای فایل‌ها در قالب‌های مختلف
- رابط کاربری گرافیکی ساده و کاربرپسند
- پشتیبانی از فایل‌های تصویری، اسناد، صوتی و ویدئویی
- امکان خروجی گرفتن از متادیتا به فرمت Excel
- ذخیره نسخه کپی از فایل‌ها
- حذف متادیتا در قالب‌های پشتیبانی‌شده
- نصب آسان از طریق نصب‌کننده ویندوز

## فرمت‌های پشتیبانی‌شده

| دسته‌بندی | فرمت‌ها |
|---|---|
| تصاویر | JPG, JPEG, PNG, TIFF, WebP, HEIC, HEIF |
| اسناد | PDF, DOCX, DOCM, XLSX, XLSM, PPTX, PPTM |
| صوتی | MP3, FLAC, M4A, OGG, WAV |
| ویدئویی | MP4, MOV, MKV, AVI, WEBM, WMV, FLV, M4V |

*میزان اطلاعات قابل استخراج به فرمت فایل و متادیتای ذخیره‌شده در آن بستگی دارد.*

## دانلود

برای دریافت نسخه ویندوز MetaScope به صفحه انتشار نسخه 1.0.0 مراجعه کنید:

**[دانلود MetaScope 1.0.0 از GitHub](https://github.com/LorinBuilds/MetaScope/releases/tag/v1.0.0)**

فایل نصب را از قسمت Assets دریافت و اجرا کنید.

## نصب از طریق سورس کد

### پیش‌نیازها

- سیستم‌عامل Windows
- Python نسخه 3.11 یا بالاتر
- وابستگی‌های موجود در فایل `requirements.txt`

### مراحل نصب

ابتدا مخزن پروژه را دریافت کنید:

```bash
git clone https://github.com/LorinBuilds/MetaScope.git
cd MetaScope
```

ساخت محیط مجازی و نصب وابستگی‌ها:

```bash
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

اجرای برنامه:

```bash
.venv\Scripts\python.exe main.py
```

## ساخت نسخه اجرایی ویندوز

MetaScope برای بسته‌بندی برنامه از PyInstaller استفاده می‌کند.

برای ساخت فایل اجرایی در ویندوز:

```bash
.venv\Scripts\python.exe build_exe.py
```

فایل اجرایی در مسیر زیر ساخته می‌شود:

```text
dist\MetaScope.exe
```

فایل `MetaScope.spec` نیز شامل تنظیمات PyInstaller است.

## ساخت نصب‌کننده ویندوز

MetaScope برای ساخت نصب‌کننده از Inno Setup استفاده می‌کند.

1. ابتدا فایل `dist\MetaScope.exe` را بسازید.
2. فایل `installer\MetaScope.iss` را با Inno Setup Compiler باز کنید.
3. گزینه Compile را اجرا کنید.
4. فایل نصب در مسیر خروجی تنظیم‌شده در اسکریپت ایجاد می‌شود.

امکانات نصب‌کننده می‌تواند شامل موارد زیر باشد:

- راهنمای نصب ویندوز
- ایجاد میانبر در Start Menu
- امکان ایجاد میانبر روی Desktop
- ثبت برنامه حذف نصب

## پشتیبانی اختیاری FFmpeg

برخی عملیات مربوط به متادیتای ویدئو ممکن است به FFmpeg نیاز داشته باشند.

می‌توانید FFmpeg را جداگانه نصب کرده و مسیر آن را به Windows PATH اضافه کنید. برای نیازمندی‌های بیشتر، تنظیمات برنامه و نصب‌کننده را بررسی کنید.

## نکات مهم

- اطلاعات قابل استخراج به فرمت فایل و متادیتای موجود در آن بستگی دارد.
- ذخیره فایل به‌صورت نسخه کپی لزوماً متادیتای فایل اصلی را تغییر نمی‌دهد.
- حذف متادیتا ممکن است فایل اصلی را تغییر دهد؛ بنابراین پیش از انجام این کار از فایل خود نسخه پشتیبان تهیه کنید.
- پیش از انتشار عمومی، فایل اجرایی و نصب‌کننده را آزمایش کنید.

## ساختار پروژه

```text
MetaScope/
├── assets/
│   ├── icons/
│   └── screenshots/
├── installer/
├── scripts/
├── src/
│   ├── core/
│   ├── gui/
│   ├── handlers/
│   └── utils/
├── tests/
├── main.py
├── build_exe.py
├── MetaScope.spec
├── requirements.txt
├── README.md
└── README.fa.md
```

## مجوز

این پروژه تحت مجوز MIT منتشر شده است. برای اطلاعات بیشتر فایل [LICENSE](LICENSE) را مطالعه کنید.

---

توسعه‌یافته توسط **[LorinBuilds](https://github.com/LorinBuilds)**.