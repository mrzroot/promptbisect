<p align="center"><a href="https://mrzroot.github.io/showcase/promptbisect/"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/mrz-banner-dark.svg"><img src=".github/assets/mrz-banner-light.svg" alt="promptbisect (پرامپت‌بایسکت): Prompt regression bisector" width="100%"></picture></a></p>

<div dir="rtl">

# promptbisect · جست‌وجوی دودویی رگرسیون پرامپت

> **`git bisect` قطعی برای پرامپت‌های سیستمی و فایل‌های راهنمای ایجنت (`AGENTS.md` / `CLAUDE.md`) — بدون نیاز به تماس با LLM.**

وقتی بعد از ده‌ها ویرایش روی پرامپت سیستمی یا فایل قواعد ایجنت ناگهان رفتار خروجی افت می‌کند، `promptbisect` دقیقاً کامیت یا نسخهٔ مقصر را در **$O(\log N)$ گام** پیدا می‌کند و تفاوت کمینه (diff) را نشان می‌دهد.

## بررسی خط زمانی

در [دموی خط زمانی](https://mrzroot.github.io/promptbisect/?lang=fa#timeline)، آزمون روی ۱۶ نسخهٔ ساختگی پرامپت انجام می‌شود. نقطهٔ شروع خطا را عوض کنید تا مسیر جست‌وجو تغییر کند. جست‌وجوی دودویی فرض می‌کند که نسخه‌ها تا یک مرز قبول می‌شوند و پس از آن خطا دارند.

## نصب و اجرا

</div>

```bash
pip install git+https://github.com/mrzroot/promptbisect
promptbisect run --git-file SYSTEM.md --must-include "strict JSON" --json
promptbisect diff good.md bad.md
```

<div dir="rtl">

- بدون وابستگی خارجی (فقط کتابخانهٔ استاندارد پایتون ۳٫۹+)
- [دموی تعاملی آنلاین](https://mrzroot.github.io/promptbisect/) · مجوز MIT

</div>
