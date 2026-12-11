# 📬 Outreach Studio

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white) ![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black) ![HTML5](https://img.shields.io/badge/HTML5-E34F26?logo=html5&logoColor=white) ![Local first](https://img.shields.io/badge/Architecture-Local%20first-00897B)

ابزار شخصی و لوکال برای مدیریت فرآیند ایمیل‌زنی به اساتید دانشگاه‌ها جهت اپلای — تولید ایمیل شخصی‌سازی‌شده با AI، ارسال واقعی از Gmail، پیگیری وضعیت هر استاد، و همگام‌سازی بین چند دستگاه روی شبکهٔ محلی. بدون هیچ سرور ابری یا دیتابیس بیرونی — همه‌چیز روی کامپیوتر خودت اجرا می‌شود.

> A local-first, AI-assisted tool for managing academic outreach to professors: generate personalized emails, send them through your own Gmail account, track reply status, and sync across your own devices — no cloud backend, no account required.

---

## ✨ امکانات

- **تولید ایمیل با AI** — با اتصال به OpenRouter (شامل مدل‌های رایگان) یا Google Gemini، برای هر استاد بر اساس پروفایل پژوهشی و علایق او ایمیل شخصی‌سازی‌شده می‌سازد.
- **جست‌وجوی خودکار اساتید** با کمک وب‌سرچ مدل (OpenRouter online plugin).
- **ارسال واقعی از Gmail** با استفاده از App Password (بدون نیاز به OAuth/Google Cloud project).
- **ذخیرهٔ Draft** مستقیم در پوشهٔ Drafts جیمیل.
- **همگام‌سازی بین دستگاه‌ها** — یک سرور کوچک پایتون روی شبکهٔ محلی (Wi-Fi) اجرا می‌شود و همهٔ دستگاه‌ها (گوشی، لپ‌تاپ) به همان دیتا دسترسی دارند.
- **جدول پیگیری کامل** با فیلتر بر اساس اولویت/وضعیت، جست‌وجو، و یادآوری خودکار پیگیری (follow-up).
- ورود/خروج گروهی با CSV/JSON/Excel، پشتیبان‌گیری JSON، خروجی برای Google Sheets.
- طراحی تمیز و واکنش‌گرا با پشتیبانی کامل از راست‌به‌چپ (RTL) و فونت وزیرمتن.

## 🖥️ ساختار پروژه

```
.
├── outreach_studio.html   # کل رابط کاربری (HTML/CSS/JS تک‌فایلی)
├── server.py              # سرور محلی: ارسال/Draft ایمیل از Gmail + ذخیرهٔ دیتای مشترک
└── outreach_data.json     # (به‌صورت خودکار ساخته می‌شود — در .gitignore است)
```

## 🚀 نصب و اجرا

پیش‌نیاز: فقط **Python 3** (چیزی نیاز به `pip install` ندارد — همه از کتابخانهٔ استاندارد پایتون استفاده شده).

```bash
git clone https://github.com/MH-Ghanbari/academic-outreach-studio.git
cd academic-outreach-studio
python server.py
```

بعد از اجرا، دو آدرس در ترمینال چاپ می‌شود:

| آدرس | برای |
|---|---|
| `http://127.0.0.1:8787/` | همین کامپیوتر |
| `http://<IP-محلی>:8787/` | بقیهٔ دستگاه‌ها روی همون Wi-Fi (گوشی، لپ‌تاپ دیگر) |

هرکدام را در مرورگر باز کنی، همان اپ لود می‌شود. در بخش «ارسال با Gmail»، آدرس سرور را با همانی که برای باز کردن صفحه استفاده کردی هماهنگ کن.

### تنظیم AI
در بخش «۲ - هوش مصنوعی»، یکی از این‌ها را انتخاب کن:
- **OpenRouter** (پیشنهادی، رایگان): [openrouter.ai/keys](https://openrouter.ai/keys) → ثبت‌نام رایگان → Create Key
- **Google Gemini**: [aistudio.google.com/apikey](https://aistudio.google.com/apikey) → Get API Key

کلید API فقط در `localStorage` مرورگر خودت ذخیره می‌شود و هرگز به سرور فرستاده نمی‌شود.

### تنظیم Gmail
برای ارسال از جیمیل باید یک **App Password** بسازی (نه پسورد اصلی اکانتت) — از تنظیمات امنیتی گوگل (نیازمند فعال بودن 2-Step Verification).

## ⚠️ نکات امنیتی مهم (قبل از استفاده حتماً بخوان)

> **Security notice:** This is a personal local-network application, not a production or multi-user service. It has no authentication and uses plain HTTP. Never expose it to the public internet or use it on an untrusted network. Do not commit credentials or personal outreach data.

- سرور روی `0.0.0.0` گوش می‌دهد و **هیچ احراز هویتی ندارد**. یعنی هر کسی که به همان شبکهٔ Wi-Fi وصل باشد می‌تواند به API سرور دسترسی داشته باشد و از App Password ذخیره‌شده برای ارسال ایمیل استفاده کند. این ابزار فقط برای استفادهٔ شخصی روی شبکهٔ خانگی/قابل‌اعتماد طراحی شده — آن را روی شبکهٔ عمومی یا سرور اینترنتی expose نکن.
- ارتباط بین مرورگر و سرور محلی روی HTTP ساده است (بدون TLS).
- فایل `outreach_data.json` شامل اطلاعات واقعی (ایمیل اساتید، متن ایمیل‌های تولیدشده، پروفایل شخصی) است و در `.gitignore` قرار دارد — **هرگز آن را commit نکن.**

## 🛠️ تکنولوژی

- Frontend: HTML/CSS/JavaScript خالص (بدون فریم‌ورک)، SheetJS برای خروجی Excel
- Backend: Python 3 (فقط کتابخانهٔ استاندارد — `http.server`, `smtplib`, `imaplib`)
- AI: سازگار با هر API که فرمت OpenAI-style chat completions یا Gemini generateContent را پشتیبانی کند

## Development and contributions

Run the offline regression tests from the repository root:

```bash
python -m unittest discover -s tests -v
```

[![Offline tests](https://github.com/MH-Ghanbari/academic-outreach-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/MH-Ghanbari/academic-outreach-studio/actions/workflows/ci.yml)

See [CONTRIBUTING.md](CONTRIBUTING.md) for privacy-safe development guidelines. Tests use synthetic records and do not send email or require credentials.

## 📄 لایسنس

MIT — آزاد برای استفاده، تغییر و توزیع.
