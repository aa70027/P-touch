**1.4.1 · Amir Rahimi · Free MIT**

## نسخهٔ ۱٫۴٫۱ — ساعت، پیش‌فرض‌ها و آخرین ورودی‌ها

در طراحی صفحه وب، برای هر فیلد ساعت «فرمت ساعت» را روی ۱۲ ساعته (AM/PM) یا ۲۴ ساعته قرار دهید. نمایش و چاپ هر دو از همین قالب پیروی می‌کنند؛ نیمه‌شب 12 AM و ظهر 12 PM است. در حالت ۱۲ ساعته، AM/PM جداگانه انتخاب می‌شود. فرم بدون سابقه، تاریخ شمسی و میلادی امروز و ساعت فعلی دستگاه کاربر را در فیلدها می‌گذارد. دکمهٔ «امروز» یا «اکنون» مقدار جاری را دوباره وارد می‌کند.

آخرین مقادیر معتبر با تغییر ورودی، پیش‌نمایش یا چاپ، در بانک برنامه ذخیره می‌شوند؛ چاپ‌کردن برای ذخیره لازم نیست. مقدار ذخیره‌شده، حتی مقدار خالی، بر پیش‌فرض امروز/اکنون اولویت دارد. حساب‌های واردشده سابقهٔ جداگانه برای هر فرم دارند و کاربران عمومی سابقهٔ همان مرورگر را می‌بینند. سابقهٔ کاربر دیگر نمایش داده نمی‌شود؛ تغییر حساب در زبانه‌ای دیگر، ذخیرهٔ فرم قدیمی را تا بازخوانی متوقف می‌کند. تغییر نوع فیلد، مقدار نامعتبر قبلی را کنار می‌گذارد؛ تغییر ۱۲/۲۴ ساعت مقدار قبلی را تبدیل می‌کند. پاک‌کردن کوکی مرورگر، هویت عمومی تازه‌ای ایجاد می‌کند. وضعیت آنلاین سبز، آفلاین/خطای ارتباط قرمز و وضعیت تأییدنشده زرد است؛ وضعیت هر ۱۵ ثانیه تازه می‌شود. پنهان‌بودن وضعیت طبق تنظیم مدیر رعایت می‌شود. بعد از آپدیت Ctrl+F5 بزنید.

## Version 1.4.1 — time format, defaults and remembered inputs

Admins choose 12-hour (AM/PM) or 24-hour format for each time field. Display and printed text follow the choice; midnight is 12 AM and noon 12 PM. Without saved history, Persian/Gregorian dates default to today and time to the user's current local time. Today/Now refreshes these values.

Valid inputs are saved to the application database while editing, previewing or printing; printing is not required. Saved values, including explicit blanks, take precedence over today/now defaults. History is scoped by form and account; anonymous visitors see only their browser identity's values. A stale form cannot save into a newly switched account. Incompatible field type changes discard restored values; 12/24 format changes convert saved times. Clearing visitor cookies creates a new anonymous identity. Online is green, offline/connection error red, and unconfirmed amber. Status refreshes every 15 seconds and respects the admin's visibility setting. Reload with Ctrl+F5 after upgrading.

## الإصدار ١٫٤٫١ — تنسيق الوقت والقيم الافتراضية والسابقة

يختار المسؤول لكل حقل وقت تنسيق ١٢ ساعة مع AM/PM أو ٢٤ ساعة، ويطابق النص المطبوع العرض. منتصف الليل 12 AM والظهر 12 PM. دون سجل سابق تبدأ التواريخ الفارسية والميلادية باليوم ويبدأ الوقت بالوقت المحلي الحالي للمستخدم. يعيد زرا اليوم والآن القيم الحالية.

تُحفظ الإدخالات الصحيحة في قاعدة البيانات أثناء التحرير أو المعاينة أو الطباعة دون اشتراط الطباعة. تتقدم القيم السابقة، حتى الفراغ المقصود، على اليوم والوقت الافتراضيين. السجل منفصل لكل نموذج وحساب؛ للزائر العام هوية متصفحه. يمنع النموذج القديم الحفظ لحساب تم تبديله حتى إعادة التحميل. يتجاهل تغيير نوع الحقل القيمة غير المتوافقة ويحوّل تغيير تنسيق الوقت القيم السابقة. ينشئ حذف الكوكيز هوية عامة جديدة. الحالة المتصلة خضراء وغير المتصلة أو خطأ الاتصال حمراء وغير المؤكدة كهرمانية؛ تُحدّث كل ١٥ ثانية وتحترم إعداد الإخفاء. حدّث بـ Ctrl+F5 بعد الترقية.

