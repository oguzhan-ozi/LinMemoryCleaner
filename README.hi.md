# LinMemoryCleaner

🌐 **Language / Dil / Langue / Idioma / Sprache / 语言 / 言語 / भाषा**: [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Español](README.es.md) | [Português](README.pt.md) | [Deutsch](README.de.md) | [中文](README.zh.md) | [日本語](README.ja.md) | [हिन्दी](README.hi.md)

किसी भी ऐप को बंद किए बिना Linux पर RAM खाली करें। **LinMemoryCleaner** Windows Memory Cleaner से प्रेरित एक नेटिव Python/GTK4 मेमोरी क्लीनर है। यह कभी भी ऐप्स को बंद नहीं करता या उन्हें सिग्नल नहीं भेजता, और swap को कभी बंद नहीं छोड़ता।

> यह एक अनौपचारिक प्रोजेक्ट है, Windows Memory Cleaner से इसका कोई संबंध नहीं है और इसमें उसका कोई कोड नहीं है।

<p align="center">
  <img src="docs/screenshot-main.png" width="420" alt="LinMemoryCleaner मुख्य विंडो">
  <img src="docs/screenshot-about.png" width="420" alt="LinMemoryCleaner परिचय विंडो">
</p>

## सुविधाएँ

- **मेमोरी क्षेत्र**, हर एक को चालू या बंद किया जा सकता है:
  - **मेमोरी कॉम्पैक्शन:** खाली मेमोरी को डीफ़्रैगमेंट करता है (`vm/compact_memory`)
  - **डर्टी पेज:** बदले गए पेज डिस्क पर लिखता है (`sync`)
  - **Dentry और inode:** वापस लेने योग्य dentry/inode कैश खाली करता है (`drop_caches=2`)
  - **पेज कैश:** साफ़ फ़ाइल कैश खाली करता है (`drop_caches=1`)
  - **वर्किंग सेट:** कर्नेल cgroup v2 `memory.reclaim` से ऐप्स की निष्क्रिय मेमोरी को swap (zram या डिस्क) में ले जाता है; ऐप्स चलते रहते हैं
  - **Swap:** swap को RAM में वापस लाता है, केवल तब जब वह सुरक्षित अंतर के साथ समा सके
- प्रोसेस को वर्किंग सेट चरण से बाहर रखा जा सकता है (डिफ़ॉल्ट `gnome-shell`)
- हर N घंटे में या खाली मेमोरी एक प्रतिशत से कम होने पर स्वचालित ऑप्टिमाइज़ेशन
- भौतिक और वर्चुअल मेमोरी (swap) के लाइव मीटर
- लॉगिन पर शुरू, छोटा करके शुरू, कम प्राथमिकता, सूचनाएँ, ऐप मेनू शॉर्टकट
- 9 इंटरफ़ेस भाषाएँ (सिस्टम भाषा का पालन करती हैं, ऐप में चुनी जा सकती हैं)

## इंस्टॉलेशन

[Releases](https://github.com/oguzhan-ozi/LinMemoryCleaner/releases/latest) पेज से पैकेज डाउनलोड करें।

**Debian / Ubuntu / Mint**

```bash
sudo apt install ./linmemorycleaner_1.0.0_all.deb
```

**Fedora / openSUSE / RHEL**

```bash
sudo dnf install ./linmemorycleaner-1.0.0-1.noarch.rpm
```

**AppImage**

```bash
chmod +x LinMemoryCleaner-x86_64.AppImage
./LinMemoryCleaner-x86_64.AppImage   # सिस्टम पर python3, PyGObject, GTK 4 और libadwaita चाहिए
```

**सोर्स से चलाएँ**

```bash
git clone https://github.com/oguzhan-ozi/LinMemoryCleaner && cd LinMemoryCleaner
python3 bin/linmemorycleaner
```

निर्भरताएँ: Python 3, PyGObject + GTK 4 + libadwaita, `pkexec` (polkit)। वर्किंग सेट चरण के लिए cgroup v2 के साथ Linux 5.19 या नया चाहिए।

## उपयोग

मेमोरी क्षेत्र चुनें और **ऑप्टिमाइज़ करें** पर क्लिक करें। कैश खाली करने के लिए root चाहिए, इसलिए पहला ऑप्टिमाइज़ेशन एक बार आपका पासवर्ड माँगता है (pkexec)। परिणाम पहले और बाद का RAM और swap उपयोग दिखाता है।

## यह कैसे काम करता है

विंडो आपके उपयोगकर्ता के रूप में चलती है। root का काम एक छोटा हेल्पर (वही फ़ाइल `--helper` के साथ) करता है, जिसे pkexec एक बार शुरू करता है और जो विंडो बंद होने तक चलता रहता है। क्रम है: swap को RAM में वापस, `sync`, `drop_caches`, वर्किंग सेट, कॉम्पैक्शन। अगर एक चरण विफल होता है, तो बाकी फिर भी चलते हैं।

## डेवलपर

**Oğuzhan Arslan** · [github.com/oguzhan-ozi](https://github.com/oguzhan-ozi)

## लाइसेंस

MIT, [`LICENSE`](LICENSE) फ़ाइल देखें।
