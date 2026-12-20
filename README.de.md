# LinMemoryCleaner

🌐 **Language / Dil / Langue / Idioma / Sprache / 语言 / 言語 / भाषा**: [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Español](README.es.md) | [Português](README.pt.md) | [Deutsch](README.de.md) | [中文](README.zh.md) | [日本語](README.ja.md) | [हिन्दी](README.hi.md)

RAM unter Linux freigeben, ohne eine Anwendung zu schließen. **LinMemoryCleaner** ist ein nativer Speicherbereiniger in Python/GTK4, inspiriert von Windows Memory Cleaner. Er beendet niemals Anwendungen, sendet ihnen keine Signale und lässt Swap nie deaktiviert.

> Inoffizielles Projekt ohne Verbindung zu Windows Memory Cleaner. Es enthält keinen Code davon.

<p align="center">
  <img src="docs/screenshot-main.png" width="420" alt="LinMemoryCleaner Hauptfenster">
  <img src="docs/screenshot-about.png" width="420" alt="LinMemoryCleaner Info-Fenster">
</p>

## Funktionen

- **Speicherbereiche**, jeder einzeln ein- und ausschaltbar:
  - **Speicherkompaktierung:** defragmentiert freien Speicher (`vm/compact_memory`)
  - **Geänderte Seiten:** schreibt geänderte Seiten auf die Festplatte (`sync`)
  - **Dentries und Inodes:** gibt den freigebbaren Dentry/Inode-Cache frei (`drop_caches=2`)
  - **Seitencache:** gibt den sauberen Dateicache frei (`drop_caches=1`)
  - **Arbeitssatz:** der Kernel verschiebt ungenutzten Anwendungsspeicher über cgroup v2 `memory.reclaim` in den Swap (zram oder Festplatte); Anwendungen laufen weiter
  - **Swap:** holt den Swap in den RAM zurück, nur wenn er mit Sicherheitsabstand hineinpasst
- Prozesse können vom Arbeitssatz-Schritt ausgenommen werden (standardmäßig `gnome-shell`)
- Automatische Optimierung alle N Stunden oder wenn der freie Speicher unter einen Prozentwert fällt
- Live-Anzeigen für physischen und virtuellen Speicher (Swap)
- Start bei der Anmeldung, minimiert starten, niedrige Priorität, Benachrichtigungen, Verknüpfung im Anwendungsmenü
- 9 Oberflächensprachen (folgt der Systemsprache, in der App wählbar)

## Installation

Laden Sie die Pakete von der Seite [Releases](https://github.com/oguzhan-ozi/LinMemoryCleaner/releases/latest) herunter.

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
./LinMemoryCleaner-x86_64.AppImage   # benötigt python3, PyGObject, GTK 4 und libadwaita auf dem System
```

**Aus dem Quellcode starten**

```bash
git clone https://github.com/oguzhan-ozi/LinMemoryCleaner && cd LinMemoryCleaner
python3 bin/linmemorycleaner
```

Abhängigkeiten: Python 3, PyGObject + GTK 4 + libadwaita, `pkexec` (polkit). Der Arbeitssatz-Schritt braucht Linux 5.19 oder neuer mit cgroup v2.

## Verwendung

Speicherbereiche auswählen und auf **Optimieren** klicken. Die erste Optimierung fragt einmal nach Ihrem Passwort (pkexec), weil das Leeren der Caches root-Rechte braucht. Das Ergebnis zeigt die RAM- und Swap-Nutzung vorher und nachher.

## Funktionsweise

Das Fenster läuft mit Ihrem Benutzer. Die root-Arbeit erledigt ein kleiner Helfer (dieselbe Datei, mit `--helper` gestartet), den pkexec einmal startet und der bis zum Schließen des Fensters läuft. Die Reihenfolge ist: Swap zurück in den RAM, `sync`, `drop_caches`, Arbeitssatz, Kompaktierung. Schlägt ein Schritt fehl, laufen die anderen trotzdem.

## Entwickler

**Oğuzhan Arslan** · [github.com/oguzhan-ozi](https://github.com/oguzhan-ozi)

## Lizenz

MIT, siehe die Datei [`LICENSE`](LICENSE).
