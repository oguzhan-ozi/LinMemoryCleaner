# LinMemoryCleaner

🌐 **Language / Dil / Langue / Idioma / Sprache / 语言 / 言語 / भाषा**: [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Español](README.es.md) | [Português](README.pt.md) | [Deutsch](README.de.md) | [中文](README.zh.md) | [日本語](README.ja.md) | [हिन्दी](README.hi.md)

Free up RAM on Linux without closing any application. **LinMemoryCleaner** is a native Python/GTK4 memory cleaner inspired by Windows Memory Cleaner. It never kills or signals applications and never leaves swap disabled.

> Unofficial project, not affiliated with Windows Memory Cleaner. It contains none of its code.

<p align="center">
  <img src="docs/screenshot-main.png" width="420" alt="LinMemoryCleaner main window">
  <img src="docs/screenshot-about.png" width="420" alt="LinMemoryCleaner About window">
</p>

## Features

- **Memory areas**, each can be turned on or off:
  - **Memory compaction:** defragments free memory (`vm/compact_memory`)
  - **Dirty pages:** writes modified pages to disk (`sync`)
  - **Dentries & inodes:** frees the reclaimable dentry/inode cache (`drop_caches=2`)
  - **Page cache:** frees the clean file cache (`drop_caches=1`)
  - **Working set:** the kernel moves idle app memory out to swap (zram or disk) through cgroup v2 `memory.reclaim`; apps keep running
  - **Swap:** moves swap back to RAM, only when it fits with a safety margin
- Processes can be excluded from the working set step (`gnome-shell` by default)
- Auto optimization every N hours or when free memory drops below a percentage
- Live physical and virtual memory (swap) meters
- Start at login, start minimized, low priority mode, notifications, application menu shortcut
- 9 interface languages (follows the system language, selectable in the app)

## Installation

Download the packages from the [Releases](https://github.com/oguzhan-ozi/LinMemoryCleaner/releases/latest) page.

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
./LinMemoryCleaner-x86_64.AppImage   # needs python3, PyGObject, GTK 4 and libadwaita on the system
```

**Run from source**

```bash
git clone https://github.com/oguzhan-ozi/LinMemoryCleaner && cd LinMemoryCleaner
python3 bin/linmemorycleaner
```

Dependencies: Python 3, PyGObject + GTK 4 + libadwaita, `pkexec` (polkit). The working set step needs Linux 5.19 or newer with cgroup v2.

## Usage

Choose the memory areas and click **Optimize**. The first optimization asks for your password once (pkexec), because cleaning the caches needs root. The result shows RAM and swap use before and after.

## How it works

The window runs as your user. Root work is done by a small helper (the same file started with `--helper`) that pkexec starts once and that stays until the window closes. The order is: swap back to RAM, `sync`, `drop_caches`, working set reclaim, compaction. If one step fails, the others still run.

## Developer

**Oğuzhan Arslan** · [github.com/oguzhan-ozi](https://github.com/oguzhan-ozi)

## License

MIT, see the [`LICENSE`](LICENSE) file.
