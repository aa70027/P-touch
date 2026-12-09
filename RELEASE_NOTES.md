# Cable Label Studio 1.4.2 · Amir Rahimi

## نسخهٔ ۱٫۴٫۲ — تنظیمات چاپ کاربر و وضعیت زنده

در «طراحی صفحه وب» هر یک از مجوزهای «اجازه تغییر اندازه فونت»، «اجازه تغییر ضخیم بودن»، «اجازه تغییر زیرخط» و «اجازه تغییر تعداد نسخه‌ها» را جداگانه فعال کنید. سقف نسخه‌های مجاز بین ۱ تا ۱۰۰۰ قابل تعیین است؛ پیش‌فرض ۱۰۰ است. گزینه‌های غیرفعال در فرم نمایش داده نمی‌شوند و سرور نیز تغییر غیرمجاز را رد می‌کند.

کاربر گزینه‌های مجاز را در «تنظیمات چاپ» فرم تغییر می‌دهد. اندازه فونت بین ۳ تا ۹۶ پوینت است. اندازه، ضخیم و زیرخط به تمام عناصر متنیِ همه صفحات همان چاپ اعمال می‌شوند؛ تصاویر و قالب اصلی ادمین تغییر نمی‌کنند. پیش‌نمایش و چاپ یکسان‌اند و سیاست متن بلند هر صفحه همچنان رعایت می‌شود؛ کوچک‌سازی خودکار ممکن است اندازهٔ نهایی را کاهش دهد. تعداد نسخه‌ها برای تمام صفحات فرم تکرار می‌شود. انتخاب‌ها با تغییر، بدون نیاز به چاپ، برای همان فرم و حساب یا مرورگر عمومی ذخیره می‌شوند. ورود با حساب دیگر سابقهٔ جداگانه دارد؛ غیرفعال‌شدن مجوز یا کاهش سقف تعداد، مقدار ذخیره‌شدهٔ غیرمجاز را کنار می‌گذارد.

وضعیت چاپگر بدون رفرش صفحه، در زبانهٔ فعال هر ۲ ثانیه بررسی می‌شود؛ بازگشت به زبانه و وصل‌شدن دوبارهٔ شبکه نیز بررسی را آغاز می‌کند. درخواست‌های هم‌زمان روی دستگاه ارسال نمی‌شوند و نتیجهٔ کوتاه وضعیت بین کاربران مشترک است. زمان تشخیص به پاسخ دستگاه/درایور هم وابسته است. سبز یعنی در دسترس بودن اتصال، قرمز یعنی آفلاین/خطای ارتباط و زرد یعنی تأییدنشده؛ این وضعیت تأیید خروج فیزیکی لیبل نیست. تنظیم ادمین برای پنهان‌کردن وضعیت رعایت می‌شود. پس از آپدیت Ctrl+F5 بزنید.

## Version 1.4.2 — user print options and live status

In Web page designer, enable font size, bold, underline and copies separately. Set Maximum user copies from 1 to 1000 (default 100). Disabled controls are hidden and unauthorized overrides are also rejected by the server.

Users change the permitted controls in Print options. Font size supports 3–96 pt. Text options apply to all text elements on every page of that print, preserving images and the original admin template. Preview and print share the same settings; each page's overflow policy still applies and automatic shrink can reduce the final size. Copies repeats the whole form. Valid choices are saved while editing, without requiring a print, per form and account or anonymous browser. Other accounts have separate history. Revoked permissions and reduced copy limits ignore incompatible saved values.

The active tab checks printer status every 2 seconds without reloading. Returning to the tab or reconnecting the browser network triggers a check. Probes do not overlap and a short result is shared across visitors. Device/driver response time also affects detection latency. Green means a reachable connection, red offline/connection error, and amber unconfirmed; none confirms physical label output. Admin status visibility is respected. Reload with Ctrl+F5 after upgrading.

## الإصدار ١٫٤٫٢ — خيارات طباعة المستخدم والحالة المباشرة

في تصميم صفحة ويب، فعّل أذونات حجم الخط والعريض والتسطير وعدد النسخ كلّاً على حدة. حدّد الحد الأقصى للنسخ بين ١ و١٠٠٠؛ الافتراضي ١٠٠. تُخفى الخيارات المعطلة ويرفض الخادم تجاوز الأذونات أيضاً.

يغيّر المستخدم الخيارات المسموحة في إعدادات الطباعة. حجم الخط من ٣ إلى ٩٦ نقطة. تنطبق خيارات النص على كل عناصر النص في جميع صفحات عملية الطباعة، مع بقاء الصور وقالب المسؤول الأصلي. تستخدم المعاينة والطباعة الإعدادات نفسها؛ تبقى سياسة النص الطويل لكل صفحة سارية وقد يقلّل التصغير التلقائي الحجم النهائي. يكرر عدد النسخ النموذج بكامل صفحاته. تُحفظ الاختيارات الصحيحة أثناء التعديل دون اشتراط الطباعة، لكل نموذج وحساب أو متصفح زائر. لكل حساب سجل منفصل. يتجاهل سحب الإذن أو خفض حد النسخ القيم السابقة غير المتوافقة.

تفحص علامة التبويب النشطة حالة الطابعة كل ثانيتين دون تحديث الصفحة، وعند العودة إلى التبويب أو عودة اتصال الشبكة. لا تتداخل عمليات الفحص وتُشارك نتيجة قصيرة بين الزوار. يعتمد التأخير أيضاً على استجابة الجهاز أو برنامج التشغيل. الأخضر اتصال متاح والأحمر انقطاع أو خطأ اتصال والكهرماني حالة غير مؤكدة؛ لا يؤكد ذلك خروج الملصق فعلياً. يُحترم إعداد المسؤول لإخفاء الحالة. حدّث بـ Ctrl+F5 بعد الترقية.
