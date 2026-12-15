<div align="center">

<img src="assets/icon.png" alt="sudo-click logo" width="128">

# sudo-click

**Uninstall apps and run everyday terminal commands with one click.**

English · [العربية](#العربية)

</div>

---

## English

**sudo-click** is a small desktop app for Linux. It shows your installed apps and the system commands you use most, and every button opens a real terminal and runs the right command for **your** distribution. You see what runs, and you type your `sudo` password in the terminal, never in the app.

### Features

**Three sections**

1. **Overview** – your distribution, kernel, CPU, memory, disk and uptime, plus the update status (up to date, N updates available, or not checked recently) with ready buttons for **Update system**, **Clean system**, **Check** and **Reload**.
2. **Uninstall apps** – lists graphical apps (from their `.desktop` entries) together with Flatpak and Snap apps, with a search box. Each row shows how the app was installed and has an **Uninstall** button that asks for confirmation, then runs the correct removal command.
3. **Commands** – 36 ready-made buttons grouped by purpose: packages, Flatpak & Snap, network, system info, disk & storage, processes & services, and power. It has a search box, and hovering a button shows the exact command it runs.

**Also**

- **Custom commands** – add your own button (a name and a command). It is saved under **Your commands** and appears in search.
- **Distribution-aware** – on first launch you pick your distribution and the commands adapt: `apt` (Debian, Ubuntu, Linux Mint, Pop!_OS), `dnf` (Fedora, RHEL / Rocky / Alma), `pacman` (Arch, Manjaro, EndeavourOS) and `zypper` (openSUSE). Your distribution is detected and highlighted for you.
- **Safe by default** – system packages (the package manager, kernel, desktop session and similar) are shown with a lock and cannot be uninstalled from the app. Uninstalling always needs a confirmation, and restart / shut down need a second click.
- **8 languages** – English, العربية, Español, Français, Deutsch, Русский, 中文 and Português, with right-to-left support for Arabic.
- **One settings page** – language, distribution, light / dark / system theme and 8 accent colors, all applied instantly.
- Commands for tools you don't have installed are hidden automatically.

### Install

Download the file for your distribution from the **Releases** page:

| Distribution | File | Command |
|---|---|---|
| Debian, Ubuntu, Linux Mint, Pop!_OS | `.deb` | `sudo apt install ./sudo-click_VERSION_amd64.deb` |
| Fedora, RHEL / Rocky / Alma | `.rpm` | `sudo dnf install ./sudo-click-VERSION-1.x86_64.rpm` |
| openSUSE | `.rpm` | `sudo zypper install ./sudo-click-VERSION-1.x86_64.rpm` |
| Arch, Manjaro, EndeavourOS | `.pkg.tar.zst` | `sudo pacman -U ./sudo-click-VERSION-1-x86_64.pkg.tar.zst` |
| Any other distribution | `.AppImage` | `chmod +x sudo-click-*.AppImage && ./sudo-click-*.AppImage` |

Replace `VERSION` with the version number in the file name. Use `SHA256SUMS.txt` from the same page to verify your download.

### Run from source

```bash
pip install flet
python3 sudo-click.py
```

### Build the packages yourself

The file `.github/workflows/build.yml` builds all packages on GitHub. Push a tag such as `v2.1.0` and the files appear on the Releases page. The version number is read from `VERSION` in `sudo-click.py`.

### Notes

- Packages are built for **x86_64** only, on Ubuntu 22.04, so they need a distribution with a similar or newer glibc.
- On apt-based systems the update status reflects the last time the package lists were refreshed. Press **Check** to refresh them.
- After a command finishes in the terminal, press **Reload** in the app to refresh the status and the app list.
- If the app does not start on your system, install `mpv` / `libmpv` and try again.
- Settings and your custom commands are stored in `~/.config/sudo-click.json`.

### Author

Idea and code by **ice7mer**. See the `LICENSE` file for the license terms.

---

<div dir="rtl" align="right">

## العربية

**sudo-click** برنامج مكتبي صغير للينكس. يعرض البرامج المثبتة عندك وأكثر أوامر النظام استخدامًا، وكل زر فيه يفتح طرفية حقيقية وينفذ الأمر الصحيح **لتوزيعتك**. ترى ما يُنفَّذ بعينك، وتكتب كلمة مرور `sudo` داخل الطرفية وليس داخل البرنامج.

### المميزات

**ثلاثة أقسام**

1. **نظرة عامة** – توزيعتك والنواة والمعالج والذاكرة والقرص ومدة التشغيل، مع حالة التحديث (محدّث، أو يوجد N تحديث، أو لم يُفحص مؤخرًا)، وأزرار جاهزة لـ **تحديث النظام** و**تنظيف النظام** و**فحص** و**إعادة تحميل**.
2. **إلغاء تثبيت البرامج** – يعرض البرامج الرسومية (من ملفات `.desktop`) مع برامج Flatpak وSnap، وفيه خانة بحث. يظهر لكل برنامج طريقة تثبيته وزر **إلغاء التثبيت** الذي يطلب تأكيدًا ثم ينفذ أمر الإزالة المناسب.
3. **الأوامر** – 36 زرًا جاهزًا مصنفة حسب الاستخدام: الحزم، وFlatpak وSnap، والشبكة، ومعلومات النظام، والأقراص والتخزين، والعمليات والخدمات، والطاقة. فيه خانة بحث، وعند تمرير المؤشر على أي زر يظهر الأمر الحقيقي الذي سينفذه.

**وأيضًا**

- **أوامر مخصصة** – أضف زرك الخاص (اسم وأمر). يُحفظ تحت تصنيف **أوامرك** ويظهر في نتائج البحث.
- **يتكيف مع توزيعتك** – تختار توزيعتك عند أول تشغيل فتتغير الأوامر وفقها: `apt` (Debian وUbuntu وLinux Mint وPop!_OS)، و`dnf` (Fedora وRHEL / Rocky / Alma)، و`pacman` (Arch وManjaro وEndeavourOS)، و`zypper` (openSUSE). ويكتشف البرنامج توزيعتك ويظلّلها لك.
- **آمن افتراضيًا** – تظهر حزم النظام (مدير الحزم والنواة وجلسة سطح المكتب وما شابهها) مع قفل ولا يمكن إلغاء تثبيتها من البرنامج. إلغاء التثبيت يحتاج دائمًا إلى تأكيد، وإعادة التشغيل والإيقاف تحتاجان نقرة ثانية.
- **8 لغات** – English والعربية وEspañol وFrançais وDeutsch وРусский و中文 وPortuguês، مع دعم الكتابة من اليمين إلى اليسار للعربية.
- **صفحة إعدادات واحدة** – اللغة والتوزيعة والثيم (فاتح أو داكن أو حسب النظام) وثمانية ألوان رئيسية، وكلها تُطبَّق فورًا.
- تختفي تلقائيًا أوامر الأدوات غير المثبتة عندك.

### التثبيت

حمّل الملف الخاص بتوزيعتك من صفحة **Releases**:

| التوزيعة | الملف | الأمر |
|---|---|---|
| Debian وUbuntu وLinux Mint وPop!_OS | `.deb` | `sudo apt install ./sudo-click_VERSION_amd64.deb` |
| Fedora وRHEL / Rocky / Alma | `.rpm` | `sudo dnf install ./sudo-click-VERSION-1.x86_64.rpm` |
| openSUSE | `.rpm` | `sudo zypper install ./sudo-click-VERSION-1.x86_64.rpm` |
| Arch وManjaro وEndeavourOS | `.pkg.tar.zst` | `sudo pacman -U ./sudo-click-VERSION-1-x86_64.pkg.tar.zst` |
| أي توزيعة أخرى | `.AppImage` | `chmod +x sudo-click-*.AppImage && ./sudo-click-*.AppImage` |

استبدل `VERSION` برقم الإصدار الموجود في اسم الملف. واستخدم الملف `SHA256SUMS.txt` من الصفحة نفسها للتأكد من سلامة التحميل.

### التشغيل من الكود

```bash
pip install flet
python3 sudo-click.py
```

### بناء الحزم بنفسك

ملف `.github/workflows/build.yml` يبني كل الحزم على GitHub. ادفع وسمًا مثل `v2.1.0` فتظهر الملفات في صفحة Releases. ويُقرأ رقم الإصدار من `VERSION` في الملف `sudo-click.py`.

### ملاحظات

- الحزم مبنية لمعمارية **x86_64** فقط وعلى Ubuntu 22.04، لذا تحتاج توزيعة بإصدار glibc مماثل أو أحدث.
- في الأنظمة المبنية على apt تعكس حالة التحديث آخر مرة حُدّثت فيها قوائم الحزم. اضغط **فحص** لتحديثها.
- بعد انتهاء الأمر في الطرفية اضغط **إعادة تحميل** في البرنامج لتحديث الحالة وقائمة البرامج.
- إن لم يعمل البرنامج على نظامك فثبّت `mpv` / `libmpv` وجرّب مرة أخرى.
- تُحفظ الإعدادات وأوامرك المخصصة في الملف `~/.config/sudo-click.json`.

### المطوّر

الفكرة والكود: **ice7mer**. راجع ملف `LICENSE` لمعرفة شروط الرخصة.

</div>
