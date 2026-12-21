# G HUB Access (NVDA add-on)

> Status: preliminary (0.4.0). Tested with NVDA 2026.3 and Logitech G HUB 2025.9 with the Astro A50 X headset.

[العربية](#العربية) | [English](#english)

## English

G HUB Access makes Logitech G HUB usable with the NVDA screen reader.

### Features

- **Battery anywhere:** press `NVDA+Shift+G` from any app to hear the headset battery level, charging state and time remaining. It talks to G HUB's local service, so G HUB does not need to be open in front.
- **Labels:** names unlabelled buttons, icons, sliders, menus and radio buttons inside G HUB (presets, routing mutes and levels, Device Settings).
- **Focus mode:** G HUB opens in focus mode, so Tab and the arrow keys move between controls.
- **Sliders:** Sidetone, Device volume, Balance and Base station brightness speak their real values (for example "Sidetone 100%", "Game 50%, Voice 50%"). Arrows, Page Up/Down, Home and End all change and save the value.
- **Mic EQ presets:** Up/Down arrows move between presets, Enter chooses one, and NVDA says "Competition selected".
- **Noise Gate:** Up/Down arrows choose Off, Night, Home or Tournament, and NVDA says the option chosen.

### Install

Download the latest `.nvda-addon` file from [Releases](../../releases), open it and accept the NVDA prompts, then restart NVDA.

### Requirements

- NVDA 2024.1 or later.
- Logitech G HUB running on the same computer.

### Change the battery shortcut

NVDA menu → Preferences → Input gestures → category "G HUB".

### Build from source

The add-on is plain Python with no external libraries. Zip the contents of the `addon` folder (not the folder itself) and rename the file to `ghubAccess-<version>.nvda-addon`.

### License

GPL v2, like NVDA.

---

<div dir="rtl">

## العربية

إضافة G HUB Access تجعل برنامج Logitech G HUB قابلًا للاستخدام مع قارئ الشاشة NVDA.

### المزايا

- **البطارية من أي مكان:** اضغط `NVDA+Shift+G` من أي برنامج لتسمع نسبة بطارية السماعة، وحالة الشحن، والوقت المتبقي. لا يلزم أن يكون G HUB مفتوحًا في الواجهة.
- **تسميات:** تضيف أسماء للأزرار والأيقونات والمنزلقات والقوائم وأزرار الاختيار التي بلا أسماء داخل G HUB.
- **وضع التركيز:** يفتح G HUB في وضع التركيز، فتتنقل بـ Tab والأسهم بين العناصر.
- **المنزلقات:** Sidetone ومستوى الصوت والتوازن وإضاءة القاعدة تنطق قيمها الحقيقية، وتُحفظ القيمة بالأسهم و Page Up/Down و Home/End.
- **إعدادات Mic EQ:** الأسهم للتنقل بين الإعدادات، و Enter للاختيار، و NVDA يقول ما اخترته.
- **Noise Gate:** الأسهم تختار Off أو Night أو Home أو Tournament، و NVDA يقول الخيار المختار.

### التثبيت

نزّل أحدث ملف `.nvda-addon` من صفحة [Releases](../../releases)، وافتحه، ووافق على رسائل NVDA، ثم أعد تشغيل NVDA.

### المتطلبات

- NVDA إصدار 2024.1 أو أحدث.
- برنامج Logitech G HUB يعمل على الجهاز نفسه.

### تغيير اختصار البطارية

قائمة NVDA ← التفضيلات ← إيماءات الإدخال ← فئة "G HUB".

### الترخيص

GPL الإصدار 2، مثل NVDA.

</div>

---

Author: Mohammed Al-Fehaida
