# Cable Label Studio 1.6.0 · Amir Rahimi

## نسخهٔ ۱٫۶٫۰ — منبع دادهٔ متصل به فرم وب

در «طراحی صفحه وب» هر فرم قبلی دکمهٔ «حذف صفحه وب» دارد. پس از تأیید حذف، فرم از فهرست حذف و لینک اشتراک آن فوراً باطل می‌شود؛ گزارش‌های چاپ قبلی حفظ می‌شوند. فایل منبع و قالب‌های دیگر حذف نمی‌شوند.

برای اتصال داده، فرم را ایجاد یا ویرایش کنید و در «منبع داده متصل به فرم» یک منبع ثبت‌شده انتخاب کنید؛ یا همان‌جا فایل را آپلود کنید یا با «انتخاب مسیر Excel در ویندوز» فایل اصلی را از پنجرهٔ ویندوز انتخاب کنید. فایل مسیر ویندوز روی رایانهٔ میزبان سرویس است، نه رایانهٔ کاربرِ فرم. شیت‌های موردنظر را تیک بزنید؛ انتخاب در همین بخش اعمال می‌شود. در «اتصال ستون‌ها به فیلدهای چاپ»، ستون هر فیلد را تعیین کنید؛ برای شیت‌هایی با عنوان ستون متفاوت، «اتصال ستون‌های اختصاصی هر شیت» را باز کنید. «مقدار خالی» یعنی عدم اتصال آن فیلد. سپس «ذخیره صفحه وب» را بزنید. نخستین ردیف هر شیت عنوان ستون‌ها محسوب می‌شود؛ داده باید جدول منظم با عنوان ستون باشد. منابع CSV یک جدول بدون شیت دارند. Excel چندشیتی و منابع آپلودشده یا مسیر اصلی پشتیبانی می‌شوند.

کاربر زیر فرم، علاوه بر جدول ذخیره‌ها در صورت اجازهٔ ادمین، «رکوردهای منبع متصل» را می‌بیند. شیت را از زبانه‌ها انتخاب کند، با کلیک روی عنوان ستون مرتب‌سازی صعودی/نزولی انجام دهد و دکمهٔ چاپ کنار رکورد را بزند. هر صفحهٔ جدول حداکثر ۵۰ رکورد دارد. مقادیر رکورد با نگاشت ذخیره‌شدهٔ ادمین چاپ می‌شوند؛ لازم نیست فیلدهای دستی دوباره وارد شوند. مجوز ورود، تنظیمات چاپ مجاز و گزارش چاپ همچنان اعمال می‌شوند. ردیف نامعتبر تا اصلاح نگاشت یا مقادیر قابل چاپ نیست. با «بازخوانی منبع متصل»، تغییرات ذخیره‌شدهٔ فایل اصلی دیده می‌شوند؛ پیش از هر چاپ نیز منبع دوباره خوانده می‌شود و رکورد تغییرکرده باید دوباره بررسی و انتخاب شود. بازخوانی یا قطع پاسخ، یک درخواست چاپ قبلی را دوباره در صف نمی‌گذارد.

تیک OK کنار هر رکورد دستی است: ردیف را کم‌رنگ می‌کند و با برداشتن تیک رنگ عادی برمی‌گردد. وضعیت در بانک نرم‌افزار، مشترک برای کاربران همان فرم ذخیره می‌شود؛ در Excel اصلی نوشته نمی‌شود و تأیید فیزیکی چاپ نیست. جابه‌جایی ردیف‌های یکتا وضعیت را حفظ می‌کند؛ تغییر محتوای ردیف یا اتصال فرم، رکورد تازه می‌سازد. ردیف‌های کاملاً یکسان بر اساس ترتیب تکرار از هم تشخیص داده می‌شوند. فرم کل عرض صفحه را استفاده می‌کند و فیلدها متناسب با عرض نمایشگر چندستونه یا در موبایل تک‌ستونه می‌شوند. پس از آپدیت Ctrl+F5 بزنید.

## Version 1.6.0 — attached data sources for web forms

Each existing form in Web page designer has Delete web page. Confirming removes it from the list and immediately revokes its shared link while retaining print reports. Source files and other templates remain available.

Create or edit a form and choose an existing Attached data source, Upload source file, or Link a Windows Excel path. A linked file belongs to the Windows service host, not the visitor's computer. Select the published sheets; selection applies immediately in this panel. Map each print field to a source column. Expand Sheet-specific column mapping for worksheets with different column headings; Empty value leaves a field unmapped. Save web page to publish. The first row in each worksheet is its header, so use a regular table with named columns. CSV supplies one table without worksheet tabs. Multi-sheet Excel, uploaded files and live Windows paths are supported.

Visitors see Attached source records alongside the saved-rows table when that table is enabled. Choose a sheet tab, click a column heading to sort ascending/descending, and print any valid row using its Print button. Tables paginate at 50 records. Printing uses server-read values and the administrator's mapping without requiring manual entry. Login policy, allowed print options and reporting still apply. Invalid rows require corrected values or mapping. Reload attached source displays saved external changes; the original file is also reread before every source-row print. A changed row must be reviewed and selected again. Refreshing or losing an acknowledgement never queues an earlier request twice.

Each row has a manual OK checkbox: checked rows fade, clearing it restores the normal color. Marks persist in the application database, shared by users of that form. They do not update the original Excel file or confirm physical printing. Reordering unique rows preserves marks; changed row contents or form bindings produce a new identity. Identical duplicate rows are distinguished by occurrence order. The public page fills the available width; input fields use responsive columns and collapse to one column on narrow phones. Press Ctrl+F5 after upgrading.

## الإصدار ١٫٦٫٠ — مصادر بيانات مرتبطة بنماذج الويب

لكل نموذج سابق في «تصميم صفحة ويب» زر «حذف صفحة الويب». بعد التأكيد يُحذف من القائمة ويُبطل رابطه فوراً مع الاحتفاظ بتقارير الطباعة. لا تُحذف ملفات المصدر أو القوالب الأخرى.

أنشئ نموذجاً أو حرره واختر «مصدر البيانات المرتبط»، أو ارفع ملفاً، أو اربط مسار Excel من نافذة Windows. الملف المرتبط موجود على حاسوب خدمة Windows وليس حاسوب الزائر. حدد الأوراق المنشورة؛ يُطبَّق الاختيار فوراً في هذه اللوحة. اربط كل حقل طباعة بعمود المصدر، وافتح «ربط خاص بكل ورقة» للأوراق ذات عناوين أعمدة مختلفة. «قيمة فارغة» تعني عدم ربط الحقل. احفظ صفحة الويب. يُعد الصف الأول من كل ورقة عناوين الأعمدة؛ استخدم جدولاً منتظماً بعناوين واضحة. يعرض CSV جدولاً واحداً دون أوراق. تُدعم ملفات Excel متعددة الأوراق والمرفوعة والمرتبطة بمسار Windows الأصلي.

يشاهد الزائر سجلات المصدر بجانب جدول الصفوف المحفوظة إن سمح المسؤول بعرضه. يختار ورقة من التبويبات، وينقر عنوان العمود للترتيب التصاعدي أو التنازلي، ويطبع أي صف صالح بزر الطباعة الخاص به. تعرض الصفحة ٥٠ سجلاً. تُقرأ قيم الصف من الخادم وفق ربط المسؤول دون إعادة إدخالها يدوياً. تبقى سياسة تسجيل الدخول وخيارات الطباعة المسموح بها والتقارير مطبقة. يتطلب الصف غير الصالح تصحيح القيم أو الربط. يعرض تحديث المصدر التغييرات المحفوظة في الملف الأصلي، ويُقرأ المصدر مجدداً قبل طباعة كل صف؛ إذا تغير الصف يجب مراجعته واختياره مجدداً. لا يكرر التحديث أو فقدان الرد طلب طباعة سابقاً.

مربع OK يدوي: يخفت الصف عند تحديده ويعود لونه عند إلغائه. تُحفظ الحالة في قاعدة التطبيق وتُشارك بين مستخدمي النموذج نفسه؛ لا تُكتب في Excel الأصلي ولا تؤكد الطباعة الفعلية. يبقى التحديد عند إعادة ترتيب الصفوف الفريدة؛ تغير المحتوى أو ربط النموذج ينشئ هوية جديدة. تُميَّز الصفوف المتطابقة بترتيب تكرارها. تستغل الصفحة العرض المتاح وتعرض الحقول في أعمدة متجاوبة أو عمود واحد على الهواتف الضيقة. اضغط Ctrl+F5 بعد التحديث.

Free MIT software · https://github.com/aa70027/P-touch

Software and isolated Windows checks validate source selection, access controls, shared marks, replay safety, deletion, layout and packaging. Physical printer acceptance remains pending; direct standalone template/database transfer remains incomplete.
