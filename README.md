# Cable Label Studio · P-touch

**Amir Rahimi** · Free / رایگان / مجاني · [MIT](LICENSE.txt)

نرم افزار پیشرفته طراحی و چاپ لیبل برای ویندوز، با رابط فارسی، انگلیسی و عربی؛ اتصال USB/Wi-Fi، Excel چندشیتی و مسیر زنده، طراحی لیبل کابل، قواعد شرطی، مدیریت کاربران و گزارش چاپ.

Advanced local Windows label designer and printing software for Brother printers: USB/Wi-Fi, multi-sheet/live-path Excel, Access, cable layouts, rules, users, reports and GitHub updates. فارسی / English / العربية

برنامج متقدم لتصميم الملصقات وطباعتها محلياً في Windows، بثلاث لغات، مع Excel متعدد الأوراق واتصال مباشر بالملف وتقارير وتحديثات GitHub.

The HTTPS updater fix from **1.1.1** remains included. Users of the affected 1.1.0 package should manually install the current installer once; user data is preserved and TLS verification remains enabled.

اصلاح HTTPS نسخهٔ **۱٫۱٫۱** در نسخهٔ فعلی هم وجود دارد؛ کاربران نسخهٔ معیوب ۱٫۱٫۰ یک بار نصب‌کنندهٔ فعلی را دستی اجرا کنند.

Patch **1.2.1** separates final-strip cutting from per-label automatic full cutting for USB/Wi-Fi, removes redundant per-label Windows RAW page wrappers and adds cut diagnostics. Physical cutter behavior still requires device validation.

Version **1.2.0** adds persistent per-file cut policies, editable cuts in Print, Persian digits, measured centering and a stay-in-designer print mode with live status notifications.

نسخهٔ **۱٫۲٫۰**: برش اختصاصی هر فایل، اعداد فارسی، وسط‌چین محتوا و ماندن در طراح همراه پیام نتیجهٔ چاپ.

## Download / دانلود / التنزيل

- [Windows x64 installer](https://github.com/aa70027/P-touch/releases/download/v1.6.0/CableLabelStudio-1.6.0-Setup.exe)
- [Portable ZIP](https://github.com/aa70027/P-touch/releases/download/v1.6.0/CableLabelStudio-1.6.0-Portable.zip)
- [Editable source](https://github.com/aa70027/P-touch/releases/download/v1.6.0/CableLabelStudio-1.6.0-Source.zip)
- [SHA-256 checksums](https://github.com/aa70027/P-touch/releases/download/v1.6.0/SHA256SUMS.txt)

Install the package, choose فارسی / English / العربية on the first screen and launch Cable Label Studio. The browser opens a loopback-only local app. No login is required initially; authentication can be enabled in Settings.

## Guides / راهنما / الأدلة

- [فارسی](README.fa.md)
- [English](README.en.md)
- [العربية](README.ar.md)
- [Release checklist and hardware limitations](NEXT_UPDATE.md)
- [Requirements and validation](ACCEPTANCE.md)

PT-E550W/P750W/P710BT use model-specific Raster profiles. P700, P900W, P950NW and listed QL models use the official Brother Windows driver; cutter/media settings remain in that driver. The generic driver profile requires manual model/media verification. Physical-printer acceptance remains pending; simulations and spool submission are not physical completion.

![Persian label designer](verification/designer-fa-v110.jpg)

## Development

Windows x64, Python 3.12. Create a virtual environment, install requirements-dev.txt and run `python run.py`. Run `python -m pytest tests -q` and `node --test tests/printing_ui.test.cjs tests/status_ui.test.cjs tests/standalone_ui.test.cjs tests/editor_ui.test.cjs tests/form_fields.test.cjs`. Build offline packages with `python build.py`; package the allowlisted source with `python package_source.py`. No remote hosting service or cloud account is required for normal printing.

User data: `%LOCALAPPDATA%\CableLabelStudio`. Installer maintenance preserves it. Linked Excel files remain external and require a separate backup. The executable is unsigned. Brother driver/software licenses are separate from this project's MIT license.

Version **1.3.0** adds original XLSX/XLSM status editing, reviewed CSV exchange with conflict detection, experimental static-image LBX packages and handoff to official Brother transfer tools. Automatic retrieval of edited device database cells is unsupported; proprietary printer backups are not CSV imports.

Version **1.3.1** adds independent designer panes, per-account collapsible property cards, retained scroll positions and five localized icon commands beside the language selector. The redundant designer heading/description are removed. Direct compilation/transfer of a field-bound template and CSV without other software remains incomplete; official mobile SDK transfer expects Transfer Manager-created BLF/PDZ. No direct-transfer implementation or hardware success is claimed.

Version **1.4.0** adds admin-designed shared print forms, the original editor, validated number/text/Persian-date/Gregorian-date/time fields, per-page lines/overflow, optional login/status, scoped LAN access and durable actor-attributed print reports with replay protection. Windows PersianCalendar is used without additional calendar packages.

Version **1.4.1** adds admin-selected 12/24-hour time, local today/now defaults, isolated durable last inputs and colored live printer status. Saved values take precedence over defaults.

Version **1.4.2** adds independently authorized font size/bold/underline/copies controls, private persistent print preferences and live status polling every 2 seconds without a page reload.

Version **1.5.0** groups complete file copies, separates repetition cuts, unlocks web print on submission and adds admin-controlled shared saved rows with print/edit/rename/delete and replay protection.

Version **1.6.0** adds deletion of published web forms, uploaded/live-path data-source attachment with per-sheet field mapping, sortable source-row printing, persistent shared manual OK marks and full-width responsive public forms. See the synchronized Persian, English and Arabic guides above.

نسخهٔ **۱٫۶٫۰**: حذف فرم‌های وب، اتصال منابع آپلودشده یا مسیر اصلی Excel، انتخاب و نگاشت شیت‌ها، چاپ و مرتب‌سازی رکوردها، تیک OK مشترک و فرم واکنشگرا در تمام عرض صفحه.

الإصدار **١٫٦٫٠**: حذف النماذج، ربط مصادر مرفوعة أو مسار Excel أصلي، اختيار الأوراق وربط الأعمدة، ترتيب السجلات وطباعتها، حالة OK مشتركة ونماذج متجاوبة بعرض الصفحة.
