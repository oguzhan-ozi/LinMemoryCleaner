# LinMemoryCleaner

🌐 **Language / Dil / Langue / Idioma / Sprache / 语言 / 言語 / भाषा**: [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Español](README.es.md) | [Português](README.pt.md) | [Deutsch](README.de.md) | [中文](README.zh.md) | [日本語](README.ja.md) | [हिन्दी](README.hi.md)

アプリを閉じずに Linux の RAM を解放します。**LinMemoryCleaner** は Windows Memory Cleaner に着想を得た、ネイティブな Python/GTK4 メモリクリーナーです。アプリを終了させたりシグナルを送ったりせず、swap を無効のまま残すこともありません。

> 非公式プロジェクトであり、Windows Memory Cleaner とは関係がなく、そのコードも含みません。

<p align="center">
  <img src="docs/screenshot-main.png" width="420" alt="LinMemoryCleaner メインウィンドウ">
  <img src="docs/screenshot-about.png" width="420" alt="LinMemoryCleaner 情報ウィンドウ">
</p>

## 機能

- **メモリ領域**（それぞれオン/オフ可能）：
  - **メモリコンパクション：** 空きメモリの断片化を解消（`vm/compact_memory`）
  - **ダーティページ：** 変更されたページをディスクに書き込む（`sync`）
  - **dentry と inode：** 回収可能な dentry/inode キャッシュを解放（`drop_caches=2`）
  - **ページキャッシュ：** クリーンなファイルキャッシュを解放（`drop_caches=1`）
  - **ワーキングセット：** カーネルが cgroup v2 の `memory.reclaim` でアプリのアイドルメモリを swap（zram またはディスク）へ移動。アプリは動作し続けます
  - **Swap：** 安全な余裕をもって収まる場合のみ swap を RAM に戻す
- プロセスをワーキングセットの手順から除外可能（既定は `gnome-shell`）
- N 時間ごと、または空きメモリが指定の割合を下回ったときに自動最適化
- 物理メモリと仮想メモリ（swap）のリアルタイムメーター
- ログイン時に起動、最小化で起動、低優先度、通知、アプリメニューのショートカット
- 9 つの表示言語（システムの言語に従い、アプリ内で選択可能）

## インストール

[Releases](https://github.com/oguzhan-ozi/LinMemoryCleaner/releases/latest) ページからパッケージをダウンロードしてください。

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
./LinMemoryCleaner-x86_64.AppImage   # システムに python3、PyGObject、GTK 4、libadwaita が必要です
```

**ソースから実行**

```bash
git clone https://github.com/oguzhan-ozi/LinMemoryCleaner && cd LinMemoryCleaner
python3 bin/linmemorycleaner
```

依存関係：Python 3、PyGObject + GTK 4 + libadwaita、`pkexec`（polkit）。ワーキングセットの手順には cgroup v2 を使う Linux 5.19 以降が必要です。

## 使い方

メモリ領域を選び、**最適化** をクリックします。キャッシュの解放には root が必要なため、最初の最適化で一度だけパスワードを求められます（pkexec）。結果には前後の RAM と swap の使用量が表示されます。

## 仕組み

ウィンドウはあなたのユーザーで動作します。root の処理は小さなヘルパー（`--helper` で起動した同じファイル）が行い、pkexec が一度だけ起動して、ウィンドウを閉じるまで動き続けます。順序は：swap を RAM に戻す、`sync`、`drop_caches`、ワーキングセット、コンパクション。ある手順が失敗しても他の手順は実行されます。

## 開発者

**Oğuzhan Arslan** · [github.com/oguzhan-ozi](https://github.com/oguzhan-ozi)

## ライセンス

MIT。[`LICENSE`](LICENSE) ファイルを参照してください。
