# LinMemoryCleaner

🌐 **Language / Dil / Langue / Idioma / Sprache / 语言 / 言語 / भाषा**: [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Español](README.es.md) | [Português](README.pt.md) | [Deutsch](README.de.md) | [中文](README.zh.md) | [日本語](README.ja.md) | [हिन्दी](README.hi.md)

无需关闭任何应用即可在 Linux 上释放内存。**LinMemoryCleaner** 是一个受 Windows Memory Cleaner 启发的原生 Python/GTK4 内存清理器。它从不结束应用或向其发送信号，也从不让 swap 保持关闭。

> 非官方项目，与 Windows Memory Cleaner 无关，不包含其任何代码。

<p align="center">
  <img src="docs/screenshot-main.png" width="420" alt="LinMemoryCleaner 主窗口">
  <img src="docs/screenshot-about.png" width="420" alt="LinMemoryCleaner 关于窗口">
</p>

## 功能

- **内存区域**，每项都可单独开关：
  - **内存规整：** 整理空闲内存碎片（`vm/compact_memory`）
  - **脏页：** 将已修改的页写入磁盘（`sync`）
  - **Dentry 和 inode：** 释放可回收的 dentry/inode 缓存（`drop_caches=2`）
  - **页缓存：** 释放干净的文件缓存（`drop_caches=1`）
  - **工作集：** 内核通过 cgroup v2 的 `memory.reclaim` 将应用的空闲内存移到 swap（zram 或磁盘）；应用继续运行
  - **Swap：** 仅在留有安全余量时将 swap 内容移回内存
- 可将进程排除在工作集步骤之外（默认 `gnome-shell`）
- 每 N 小时或空闲内存低于某个百分比时自动优化
- 物理内存和虚拟内存（swap）实时指示
- 开机启动、最小化启动、低优先级、通知、应用菜单快捷方式
- 9 种界面语言（跟随系统语言，可在应用中选择）

## 安装

从 [Releases](https://github.com/oguzhan-ozi/LinMemoryCleaner/releases/latest) 页面下载软件包。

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
./LinMemoryCleaner-x86_64.AppImage   # 系统中需要 python3、PyGObject、GTK 4 和 libadwaita
```

**从源码运行**

```bash
git clone https://github.com/oguzhan-ozi/LinMemoryCleaner && cd LinMemoryCleaner
python3 bin/linmemorycleaner
```

依赖：Python 3、PyGObject + GTK 4 + libadwaita、`pkexec`（polkit）。工作集步骤需要 Linux 5.19 或更新版本并启用 cgroup v2。

## 使用

选择内存区域并点击 **优化**。由于清理缓存需要 root 权限，第一次优化时会询问一次密码（pkexec）。结果会显示优化前后的内存和 swap 使用量。

## 工作原理

窗口以你的用户身份运行。root 操作由一个小助手（以 `--helper` 启动的同一文件）完成，pkexec 只启动它一次，它会一直运行到窗口关闭。顺序为：swap 移回内存、`sync`、`drop_caches`、工作集、内存规整。某一步失败时，其余步骤仍会执行。

## 开发者

**Oğuzhan Arslan** · [github.com/oguzhan-ozi](https://github.com/oguzhan-ozi)

## 许可证

MIT，见 [`LICENSE`](LICENSE) 文件。
