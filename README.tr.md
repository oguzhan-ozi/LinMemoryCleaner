# LinMemoryCleaner

🌐 **Language / Dil / Langue / Idioma / Sprache / 语言 / 言語 / भाषा**: [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Español](README.es.md) | [Português](README.pt.md) | [Deutsch](README.de.md) | [中文](README.zh.md) | [日本語](README.ja.md) | [हिन्दी](README.hi.md)

Linux'ta hiçbir uygulamayı kapatmadan RAM'i boşaltın. **LinMemoryCleaner**, Windows Memory Cleaner'dan esinlenen yerel bir Python/GTK4 bellek temizleyicisidir. Uygulamaları asla kapatmaz ya da onlara sinyal göndermez, swap'ı asla kapalı bırakmaz.

> Resmi olmayan bir projedir, Windows Memory Cleaner ile bağlantısı yoktur ve onun kodunu içermez.

<p align="center">
  <img src="docs/screenshot-main.png" width="420" alt="LinMemoryCleaner ana pencere">
  <img src="docs/screenshot-about.png" width="420" alt="LinMemoryCleaner Hakkında penceresi">
</p>

## Özellikler

- **Bellek alanları**, her biri açılıp kapatılabilir:
  - **Bellek birleştirme:** boş belleği birleştirir (`vm/compact_memory`)
  - **Kirli sayfalar:** değiştirilmiş sayfaları diske yazar (`sync`)
  - **Dentry ve inode:** geri alınabilir dentry/inode önbelleğini boşaltır (`drop_caches=2`)
  - **Sayfa önbelleği:** temiz dosya önbelleğini boşaltır (`drop_caches=1`)
  - **Çalışma kümesi:** kernel, boştaki uygulama belleğini cgroup v2 `memory.reclaim` ile swap'a (zram veya disk) taşır; uygulamalar çalışmaya devam eder
  - **Swap:** swap'ı RAM'e geri alır, yalnızca güvenli payla sığıyorsa
- İşlemler çalışma kümesi adımından hariç tutulabilir (varsayılan: `gnome-shell`)
- Her N saatte bir ya da boş bellek belirli bir yüzdenin altına düşünce otomatik optimizasyon
- Canlı fiziksel ve sanal bellek (swap) göstergeleri
- Açılışta başlatma, simge durumunda başlatma, düşük öncelik, bildirimler, uygulama menüsü kısayolu
- 9 arayüz dili (sistem dilini izler, uygulama içinden seçilebilir)

## Kurulum

Paketleri [Releases](https://github.com/oguzhan-ozi/LinMemoryCleaner/releases/latest) sayfasından indirin.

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
./LinMemoryCleaner-x86_64.AppImage   # sistemde python3, PyGObject, GTK 4 ve libadwaita gerekir
```

**Kaynaktan çalıştırma**

```bash
git clone https://github.com/oguzhan-ozi/LinMemoryCleaner && cd LinMemoryCleaner
python3 bin/linmemorycleaner
```

Bağımlılıklar: Python 3, PyGObject + GTK 4 + libadwaita, `pkexec` (polkit). Çalışma kümesi adımı cgroup v2 ile Linux 5.19 veya üstünü gerektirir.

## Kullanım

Bellek alanlarını seçin ve **Optimize et**'e tıklayın. Önbellekleri temizlemek root gerektirdiği için ilk optimizasyonda parolanız bir kez sorulur (pkexec). Sonuç, öncesi ve sonrası RAM ve swap kullanımını gösterir.

## Nasıl çalışır

Pencere sizin kullanıcınızla çalışır. Root işleri küçük bir yardımcı (aynı dosyanın `--helper` ile başlatılmış hali) yapar; pkexec onu bir kez başlatır ve pencere kapanana kadar açık kalır. Sıra: swap'ı RAM'e geri alma, `sync`, `drop_caches`, çalışma kümesi, birleştirme. Bir adım başarısız olursa diğerleri yine çalışır.

## Geliştirici

**Oğuzhan Arslan** · [github.com/oguzhan-ozi](https://github.com/oguzhan-ozi)

## Lisans

MIT, [`LICENSE`](LICENSE) dosyasına bakın.
