<div dir="rtl">

# promptbisect · جست‌وجوی دودویی رگرسیون پرامپت

> **`git bisect` قطعی برای پرامپت‌های سیستمی و فایل‌های راهنمای ایجنت (`AGENTS.md` / `CLAUDE.md`) — بدون نیاز به تماس با LLM.**

وقتی بعد از ده‌ها ویرایش روی پرامپت سیستمی یا فایل قواعد ایجنت ناگهان رفتار خروجی افت می‌کند، `promptbisect` دقیقاً کامیت یا نسخهٔ مقصر را در **$O(\log N)$ گام** پیدا می‌کند و تفاوت کمینه (diff) را نشان می‌دهد.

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
