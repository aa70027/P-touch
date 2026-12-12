# Cable Label Studio 1.5.0 · Amir Rahimi

## نسخهٔ ۱٫۵٫۰ — برش تکرار فایل و جدول ذخیره‌های فرم

تکرار کامل فایل اکنون به ترتیب «همهٔ تکرارهای فایل اول، سپس همهٔ تکرارهای فایل دوم» اجرا می‌شود. در تنظیمات عمومی و برش اختصاصی هر فایل، گزینهٔ مستقل «بین تکرارهای کامل یک فایل» اضافه شده است. اولویت: پایان آخرین فایل، مرز دو فایل، مرز تکرار کامل فایل، پایان رکورد، بین صفحات. گزینهٔ پیش‌فرض «مانند برش پایان رکورد» سازگاری تنظیمات قبلی را حفظ می‌کند. «تکرار هر صفحه» همچنان هر صفحه را جدا تکرار می‌کند؛ «تکرار هر فایل» تمام صفحات و رکوردهای همان فایل را تکرار می‌کند. تعداد نسخهٔ فرم وب نیز کل فرم را تکرار می‌کند.

برای دو فایل سه‌صفحه‌ای و چهار نسخه از هر فایل: تکرار هر صفحه ۱، تکرار هر فایل ۴، بین صفحات بدون برش، بین تکرارهای کامل یک فایل نیم‌برش، بین فایل‌ها برش کامل، پایان آخرین فایل برش کامل. برای یک رکورد، پایان رکورد را نیز بدون برش قرار دهید. خروجی ۲۴ صفحه، ۶ نیم‌برش و ۲ برش کامل است. این ترتیب با شبیه‌ساز USB و اتصال TCP آزمایشی بررسی شده؛ برش فیزیکی روی چاپگر شما هنوز تأیید نشده است. در مدل‌های مبتنی بر درایور Windows، تنظیم برش همچنان در اختیار درایور است.

دکمهٔ چاپ فرم پس از وضعیت «ارسال‌شده» یا پایان شبیه‌سازی دوباره آزاد می‌شود. قطع ارتباط دریافت وضعیت، چاپ را خودکار دوباره نمی‌فرستد؛ دکمهٔ پیگیری همان درخواست قبلی را بررسی می‌کند. ارسال موفق به معنی تأیید خروج فیزیکی لیبل نیست.

ادمین در ویرایش هر فرم، «نمایش جدول ذخیره‌ها»، «اجازه ذخیره سطر جدید» و «اجازه ویرایش، تغییر نام و حذف سطرها» را مستقل فعال می‌کند. پیش‌فرض فهرست، مشترک برای کاربران همان فرم است؛ حالت شخصی هم قابل انتخاب است. فهرست مشترک شامل مقادیر قابل مشاهده برای همهٔ کسانی است که مطابق تنظیم ورود، به لینک همان فرم دسترسی دارند؛ مجوز ویرایش/حذف در این حالت برای کل فهرست اعمال می‌شود. تغییر حالت نمایش، ردیف‌های شخصی قبلی را به فهرست مشترک منتقل نمی‌کند. حالت فقط نمایش، ردیف‌های قبلی را برای چاپ نشان می‌دهد و افزودن یا تغییر آنها را نمی‌پذیرد.

کاربر تیک «ذخیره مقادیر این فرمان چاپ در جدول» را فعال می‌کند. هر فرمان معتبرِ پذیرفته‌شده، یک ردیف شماره‌دار در پایین فرم ذخیره می‌کند؛ حتی اگر چاپ پس از پذیرش ناموفق شود. تلاش مجدد برای پیگیری همان درخواست، ردیف یا چاپ تکراری ایجاد نمی‌کند. این جدول با یادآوری خودکار آخرین ورودی‌ها تفاوت دارد. هر ردیف دکمه‌های چاپ، حذف، تغییر نام و ویرایش مقادیر دارد، مطابق مجوزهای ادمین. ویرایش، مقادیر را به فرم می‌آورد؛ برای ثبت، «ذخیره تغییرات» را بزنید. چاپ ردیف موجود، از مقادیر ذخیره‌شده استفاده می‌کند و ردیف تازه‌ای نمی‌سازد. تنظیمات چاپ ذخیره‌شده فقط تا حد مجوزهای فعلی ادمین اجرا می‌شوند. تغییر فیلدهای الزامی ممکن است پیش از چاپ نیازمند ویرایش ردیف باشد. جدول هر بار ۵۰ ردیف نشان می‌دهد؛ «ردیف‌های قدیمی‌تر» ادامه را بارگذاری می‌کند. پس از آپدیت صفحه را بازخوانی کنید؛ در صورت نمایش رابط قبلی Ctrl+F5 بزنید.

## Version 1.5.0 — file-copy cuts and saved web-form rows

Complete file copies now run as all copies of file A, followed by all copies of file B. General and per-file cut settings include Between complete copies of one file. Priority is final job, file boundary, complete-file-copy boundary, record boundary, then page. The default Use end-of-record cut preserves older settings. Copies of each page still repeats each page separately; Copies of each file repeats all pages/records of that file. Web-form copies repeat the complete form too.

For two three-page files with four copies each: page copies 1, file copies 4, between pages none, between file copies half, between files full, final file full; for one record set end-of-record to none too. This produces 24 pages, six half cuts and two full cuts. USB spool mocks and TCP loopback verify the stream; physical cutter acceptance remains pending. Windows-driver models retain driver-owned cutter properties.

The web Print button unlocks when the server reports submitted, or simulation ends. A lost status response never automatically resends print data; Check previous request follows the existing ticket. Submission is not physical completion.

Admins independently grant Show saved rows table, Allow saving new rows, and Allow editing/renaming/deleting rows. The default table is shared among users of the same form; personal scope is optional. Shared values are visible to everyone allowed to open that form's link under its login policy; management permission applies to the shared list. Changing scope does not expose previously private rows. View-only access permits printing existing rows while denying creation and mutation.

With Save this print request’s values in the table checked, each valid accepted command creates a numbered row below the form, even if printing subsequently fails. Retrying the same request creates neither a second row nor another print. This is separate from last-input restoration. Buttons print, delete, rename and edit according to current admin permissions. Edit loads the row into the form; Save changes commits it. Printing a stored row uses its saved values without making another row. Stored print options remain subject to current permissions and copy limits. Changed required fields can require row editing before reprint. The list loads 50 rows at a time; Older rows loads more. Reload after upgrading, or Ctrl+F5 if the old interface remains.

## الإصدار ١٫٥٫٠ — قطع نسخ الملفات وصفوف النماذج المحفوظة

تُطبع الآن جميع نسخ الملف الأول ثم جميع نسخ الملف الثاني. أُضيف خيار مستقل للقطع بين النسخ الكاملة للملف نفسه في الإعدادات العامة والخاصة بكل ملف. الأولوية: نهاية المهمة ثم حد الملف ثم حد نسخة الملف ثم نهاية السجل ثم الصفحة. يحافظ الخيار الافتراضي «مثل قطع نهاية السجل» على التوافق السابق. يكرر عدد نسخ الصفحة كل صفحة منفردة؛ وتكرر نسخ الملف جميع صفحاته وسجلاته. يكرر عدد نسخ نموذج الويب النموذج كاملاً أيضاً.

لملفين من ثلاث صفحات وأربع نسخ لكل ملف: نسخ الصفحة ١، نسخ الملف ٤، دون قطع بين الصفحات، نصف قطع بين نسخ الملف، قطع كامل بين الملفين وفي النهاية؛ وللسجل الواحد اجعل قطع نهاية السجل دون قطع أيضاً. الناتج ٢٤ صفحة و٦ أنصاف قطع وقطعتان كاملتان. اختُبر تدفق الأوامر بمحاكاة USB وTCP محلي؛ لم يُؤكّد القطع الفعلي على الجهاز. تبقى إعدادات القاطع للطرازات المعتمدة على برنامج تشغيل Windows ضمن ذلك البرنامج.

يتاح زر الطباعة مجدداً عند حالة الإرسال الفعلية للخادم أو انتهاء المحاكاة. لا يعيد انقطاع متابعة الحالة إرسال البيانات تلقائياً؛ تتابع أداة الطلب السابق التذكرة نفسها. لا يعني الإرسال اكتمال الطباعة الفعلية.

يمنح المسؤول أذونات عرض الجدول وحفظ صف جديد وتحرير الصفوف وتسميتها وحذفها بشكل مستقل. الجدول الافتراضي مشترك لمستخدمي النموذج نفسه، مع خيار شخصي. يرى القيم المشتركة كل من تسمح له سياسة الدخول بفتح رابط النموذج؛ وتسري أذونات الإدارة على الفهرس المشترك. لا يكشف تغيير النطاق الصفوف الشخصية القديمة. يسمح وضع العرض فقط بطباعة الصفوف السابقة ويمنع الإضافة والتعديل.

عند تفعيل حفظ قيم أمر الطباعة، يُحفظ صف مرقم أسفل النموذج لكل أمر صحيح مقبول، حتى إن فشلت الطباعة لاحقاً. لا تكرر إعادة متابعة الطلب الصف أو الطباعة. يختلف ذلك عن استعادة آخر إدخال. توفر الصفوف أزرار الطباعة والحذف والتسمية والتحرير وفق الأذونات الحالية. يحمل التحرير القيم إلى النموذج ويثبتها زر حفظ التعديلات. تستخدم إعادة طباعة الصف قيمه المحفوظة دون إنشاء صف جديد. تخضع خيارات الطباعة المحفوظة للأذونات وحد النسخ الحاليين. قد يلزم تحرير الصف عند تغيير الحقول المطلوبة. يُحمّل الجدول ٥٠ صفاً في كل مرة، وتتيح صفوف أقدم تحميل المزيد. أعد تحميل الصفحة بعد التحديث أو استخدم Ctrl+F5 إذا بقيت الواجهة السابقة.
