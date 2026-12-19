# rawin360.ir

وب‌سایت راوین ۳۶۰: یک صفحه‌ی ایستا (HTML و CSS، بدون JavaScript و بدون مرحله‌ی build) که روی GitHub Pages منتشر می‌شود.

## ساختار

| مسیر | چه چیزی |
|---|---|
| `site/` | همه‌ی آنچه منتشر می‌شود |
| `site/index.html` | صفحه‌ی اصلی؛ CSS درون همین فایل است تا صفحه با یک درخواست رندر شود |
| `site/404.html` | صفحه‌ی «پیدا نشد» |
| `site/assets/fonts/` | وزیرمتن، زیرمجموعه‌ی فارسی و لاتین (مجوز OFL کنارش) |
| `site/assets/icons/`، `site/assets/og.png` | نشان، فاوآیکن و تصویر پیش‌نمایش اشتراک‌گذاری |
| `robots.txt`، `sitemap.xml`، `site.webmanifest` | سئو و PWA |
| `tools/og-image.html` | قالب ساخت `og.png` (۱۲۰۰×۶۳۰) |
| `.github/workflows/pages.yml` | انتشار خودکار |

## شاخه‌ها و انتشار

- همه‌ی کارها روی `dev`. شاخه‌ی `main` فقط با merge از `dev` تغییر می‌کند.
- هر push به `main` (یعنی هر merge) workflow را اجرا می‌کند: HTML اعتبارسنجی و پوشه‌ی `site/` منتشر می‌شود.
- مخزن با `--object-format=sha256` ساخته شده است. workflow به‌جای `actions/checkout` خودش `git clone` می‌کند.

### تنظیم یک‌باره در GitHub

1. **Settings → Pages → Build and deployment → Source:** گزینه‌ی **GitHub Actions**.
2. **Custom domain:** `rawin360.ir` و پس از تأیید DNS، تیک **Enforce HTTPS**.
3. **DNS دامنه:** چهار رکورد `A` برای `rawin360.ir` به `185.199.108.153`، `185.199.109.153`، `185.199.110.153`، `185.199.111.153`، و رکورد `CNAME` برای `www` به `<owner>.github.io`.

## اجرای محلی

```sh
python3 -m http.server 8000 --directory site
```

اعتبارسنجی، همان که CI اجرا می‌کند:

```sh
npx --yes html-validate@9.4.0 site/*.html
```

## ساخت دوباره‌ی og.png

`tools/og-image.html` را از روی یک سرور محلی (نه `file://`، تا قلم بارگذاری شود) با پنجره‌ی ۱۲۰۰×۶۳۰ باز کنید و از آن عکس بگیرید، مثلاً با Playwright.
