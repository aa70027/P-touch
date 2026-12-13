# Release 1.1.0 checklist / چک‌لیست نسخهٔ ۱٫۱٫۰ / قائمة الإصدار ١٫١٫٠

Recorded and implemented: 2026-11-13 · Asia/Tehran

**فارسی:** شش درخواست آپدیت قبلی و درخواست‌های جدید در کد و رابط نسخهٔ ۱٫۱٫۰ پیاده‌سازی شده‌اند. تیک‌ها وضعیت پیاده‌سازی نرم‌افزار را نشان می‌دهند؛ آزمون فیزیکی چاپگر، صحت ابعاد، برش و اتصال با دستگاه واقعی همچنان باید جدا انجام شود. محدودیت‌های مسیر درایور ویندوز در سه راهنما ثبت شده‌اند.

**English:** Checkmarks represent implemented software paths, not physical printer certification. Tests distinguish mock discovery, software simulation, Windows integration and real device acceptance. Model-specific driver limitations are explicit in all guides.

**العربية:** العلامات تخص تنفيذ مسارات البرنامج، ولا تعني اعتماد طابعة فعلية. اختبارات الأجهزة والقطع والأبعاد تبقى منفصلة، وحدود مسار برنامج تشغيل Windows موثقة.

## Accepted update requirements

- [x] **NU-01:** First wizard question in three languages, with simultaneous فارسی / English / العربية buttons. Mode/path questions appear only after selection. Built native wizard; native desktop visual/input verification remains unavailable on this host.
- [x] **NU-02:** Multi-sheet XLSX/XLS import, one/many sheet selection, unioned columns, `_sheet` identity, combined row limit. Two-sheet file exercised through API and web UI.
- [x] **NU-03:** Native Windows file picker, private linked source path, change path, fresh pre-preview/pre-job reads, missing/locked-file errors, saved dataset binding. Integration test modifies the original workbook and verifies fresh preview/job snapshot without uploading. Interactive native picker needs final desktop acceptance.
- [x] **NU-04:** Official GitHub Releases check, stable/preview selection, verified download, persistent progress/events/error/log page, backup and native update/restart helper. Integrity failures block execution. Windows update handoff tested separately from network download.
- [x] **NU-05:** Brother USB PnP model/hardware IDs independent of driver, installed queues/drivers, SNMP network identity, unknown states, installer detection option. USB/network identity tests use controlled fixtures; no physical model certification is implied.
- [x] **NU-06:** Model catalog, capability-based widths/resolutions/cuts, native Raster family plus official Windows-driver transport, generic driver option, official Brother download pages/direct-file downloads with progress/errors. Hardware/driver-dependent controls are disclosed rather than assumed.

## Additional requested changes

- [x] Creator **Amir Rahimi**, project link and free MIT license in installer, sidebar below version, footer on every app view and login screen.
- [x] Persian repository description including **نرم افزار پیشرفته طراحی و چاپ لیبل**; bilingual project README.
- [x] Local subnet MAC-to-IP discovery with progress, exact MAC matching and automatic resolution before printing; stale/mismatched addresses block printing.
- [x] Stable DNS hostname option and DHCP reservation guidance for changing IP addresses.
- [x] Separate Wireless Direct and router Infrastructure configuration guidance, Windows Wi-Fi settings action and official model documentation links.
- [x] Persian, English and Arabic guides updated and included in source/Windows packages; GitHub source/release publication tracked with release artifacts.

## Acceptance still required on real hardware

- [ ] Actual PT-E550W USB and Wi-Fi output, direct/router modes, changing DHCP lease, matching cassette, dimensions and cutter/quality combinations.
- [ ] Each additional physical model and official driver, media dimensions/cutter settings and supported special media.
- [ ] Real Access database import with the matching 64-bit ODBC driver.
- [ ] Native desktop appearance/input and file selection on the user's interactive Windows desktop; browser UI tests do not replace this.

See [فارسی](README.fa.md), [English](README.en.md), [العربية](README.ar.md) and [validation details](ACCEPTANCE.md).

Repository: https://github.com/aa70027/P-touch

## Patch 1.1.1 — 2026-11-18

- [x] Reproduced the 1.1.0 frozen HTTPS failure and identified its missing certificate-policy runtime file.
- [x] Bundle the exact required policy without disabling certificate or hostname verification.
- [x] Add real frozen GitHub HTTPS checking and persistent detailed update diagnostics.
- [x] Document one-time manual upgrade from the affected 1.1.0 installer in all three languages.

## Version 1.2.0 — 2026-11-27

- [x] Fresh general cut defaults and persistent per-file overrides, with explicit reset to inheritance.
- [x] Four editable boundary controls per selected file in Print; private-copy handling for shared/unsaved designs.
- [x] Persian digit rendering after data/formulas, persisted per page without changing source/code payloads.
- [x] Measured selected-element and error-group centering; actionable oversized/margin conflicts.
- [x] Queue/stay destination, per-user browser preference, brief result toasts and inline confirmation/cancellation.

Software tests distinguish queued/submitted/simulated results from physical printer completion.

## Patch 1.2.1 — 2026-11-27

- [x] Separate final-strip feed/cut from automatic full-cut-each-label in the shared USB/Wi-Fi encoder; emit cut-each-one only for intermediate full cuts.

- [x] Preserve one RAW document per continuous USB segment without Windows page wrappers around each label.
- [x] Five-copy USB/TCP byte-stream regressions, confirmation segments and partial-write abort checks.
- [x] Record submitted per-page cutting policies without label content in technical logs.
- [ ] Confirm the reported extra full cuts are resolved on the user device; the user reported Wi-Fi; physical acceptance remains required.

## Development: standalone transfer and original Excel status

- [x] Owner-only original XLSX/XLSM status editing with stable per-sheet IDs, optimistic concurrency, Windows writer locking, backup/history and literal status values.
- [x] Persian/English/Arabic status UI and guides; simulation/submission never mark a record as physically complete.
- [x] Two-record synthetic CSV/XLSX test data prepared. These are not real device backups.
- [ ] Native conversion of the application design to a transferable Brother template and actual USB/Wi-Fi transfer through verified tooling.
- [ ] Read edited device database values, associate them with stable IDs, preview conflicts and synchronize the original Excel.
- [ ] Verify software-to-device and device-to-software changes with real PT-E550W data. Current printer is unreachable from the development environment and Brother transfer tools are absent.
- [ ] Complete native/device integration before publishing a release claiming both directions are supported.

## Version 1.3.0 — 2026-11-28

- [x] Release original Excel status editing and reviewed CSV exchange with baseline identity, concurrent status/data conflicts, stable-ID row reorder handling and idempotent application.
- [x] Experimental static-image LBX export, one template per record/page, rendered PNGs, raw data CSV, unique template mapping and three-language guides.
- [x] Discover/open installed official P-touch Editor, Transfer Manager and BRAdmin tools; explicit USB/Wi-Fi transfer steps and no false transfer acknowledgements.
- [ ] Actual LBX acceptance in P-touch Editor and PT-E550W, free-slot/memory checks and physical output.
- [ ] Automatic edited-cell retrieval from the printer. This remains unsupported; CSV import is the supported file-mediated return workflow and does not parse proprietary backups.

## Version 1.3.1 — designer workspace

- [x] Independent desktop inspector scrolling; preview/data share a separate pane and narrow screens retain normal flow.
- [x] Preserve pane scrolling when label properties rerender.
- [x] Accessible collapsible property cards, remembered per account/browser.
- [x] Five localized, accessible icon commands beside language selection; remove redundant heading/description.
- [ ] Direct generation and transfer of linked template/database without any other software. Research: official mobile transfer API accepts Transfer Manager-created BLF/PDZ; no validated standalone Windows converter or binary package specification available. Actual printer is unreachable from this host. This requirement is NOT delivered by 1.3.1.

Sources: https://support.brother.com/g/s/es/htmldoc/mobilesdk/reference/android/printer.html#transfer and https://support.brother.com/g/s/es/dev/en/setting/transfer_file/index.html

- [x] Retry atomic update state replacement under transient Windows reader/scanner contention without deleting the old state; preserve persistent error reporting.

## Version 1.4.0 — 2026-12-09

- [x] Shared web print form CRUD, enabled/revoked links, optional login and printer state.
- [x] Original designer with 1–3 lines and overflow settings per page; typed field validation and prefixes.
- [x] Guest/authenticated actor reports, durable reservation before queueing and request replay protection.
- [x] LAN forms opt-in with local-only management routes; no automatic firewall/proxy changes.
- [x] Browser walkthrough of creation, original editor, save/link, public preview and logged print failure with no configured printer.
- [ ] Physical printer acceptance; no hardware success claimed.

## Version 1.4.1

- [x] Per-field 12/24-hour display/print validation and compatible history conversion.
- [x] Local Gregorian/Persian today and current-time defaults; saved values override defaults, with Today/Now controls.
- [x] Durable account/form or visitor/form last values with CSRF and account-context binding.
- [x] Green/red/amber printer state and 15-second polling honoring visibility.

## Version 1.4.2

- [x] Independent admin permissions for user font size, bold, underline and bounded copies.
- [x] Private persistent preferences, current permission validation, original template preservation and replay hashing including options.
- [x] Active-tab status polling every 2 seconds with shared non-overlapping probes and no browser caching.

## درخواست‌های آپدیت بعدی — ۲۰۲۶-۱۲-۱۲ — اجرای نسخهٔ ۱٫۵٫۰ با درخواست بعدی کاربر

این موارد ابتدا برای آینده ثبت شدند؛ کاربر در درخواست بعدی، اجرای همهٔ موارد و انتشار نسخهٔ جدید را مجاز کرد. فهرست به درخواست کاربر به‌صورت مشترک برای کاربران همان فرم پیاده‌سازی شد.

- [x] رفع مشکل گزارش‌شدهٔ فرم وب: بعد از ارسال چاپ، دکمهٔ «چاپ لیبل» آزاد نمی‌شود و نشانگر انتظار ادامه دارد. پس از ارسال دادهٔ چاپ به دستگاه، دکمه برای فرمان چاپ جدید آزاد شود؛ ارسال موفق با تأیید خروج فیزیکی اشتباه نشود و پیگیری/تلاش مجددِ یک درخواست، چاپ تکراری ناخواسته ایجاد نکند. علت نرم‌افزاری: فرم وضعیت sent را انتظار می‌کشید، درحالی‌که صف submitted یا simulated برمی‌گرداند.
- [x] افزودن تیک «ذخیره مقادیر واردشده» در فرم وب، در صورت اجازهٔ ادمین. با فعال بودن تیک، ورودی‌های هر فرمان چاپ در یک ردیف ذخیره شوند و جدول ردیف‌های ذخیره‌شده پایین همان فرم نمایش داده شود. این جدول با بازیابی خودکار آخرین ورودی‌ها تفاوت دارد.
- [x] نام پیش‌فرض هر ردیف یک شماره باشد؛ هر ردیف دکمه‌های «چاپ»، «حذف»، «تغییر نام» و «ویرایش مقادیر فیلدها» داشته باشد.
- [x] ادمین برای هر فرم مجوز «نمایش جدول ذخیره‌ها» و «ذخیره ردیف جدید» را مستقل تعیین کند؛ حالت نمایش فهرست بدون امکان ذخیرهٔ جدید نیز پشتیبانی شود. مجوزها در سرور هم کنترل و محدودهٔ دسترسی کاربران/بازدیدکنندگان حفظ شود.

## Version 1.5.0

- [x] Group complete copies per document, independent repetition cuts, final/file/repeat/record/page priority and legacy fallback.
- [x] USB spool and TCP loopback regression: two three-page files, four copies, six half cuts and two full cuts.
- [x] Terminal web states unlock controls; unknown submissions retry only the same request/ticket.
- [x] Shared saved rows by default, independent view/create/manage permissions, numbered snapshots, row actions, schema validation and bounded pagination.
- [ ] Physical acceptance of the reported multi-file cut scenario on the actual printer.

## Version 1.6.0

- [x] Delete web forms, revoke their links and retain print history.
- [x] Attach existing/uploaded/live Windows sources to forms with selected worksheets and common/per-sheet field mapping.
- [x] Public sheet tabs, sortable paginated records, server-resolved row printing and shared persistent manual OK marks.
- [x] Full-width responsive multi-column public forms; synchronized three-language guides.
- [ ] Physical acceptance on the target printer remains pending.
