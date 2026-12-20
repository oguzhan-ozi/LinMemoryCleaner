# LinMemoryCleaner

🌐 **Language / Dil / Langue / Idioma / Sprache / 语言 / 言語 / भाषा**: [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Español](README.es.md) | [Português](README.pt.md) | [Deutsch](README.de.md) | [中文](README.zh.md) | [日本語](README.ja.md) | [हिन्दी](README.hi.md)

Libérez de la RAM sous Linux sans fermer aucune application. **LinMemoryCleaner** est un nettoyeur de mémoire natif en Python/GTK4, inspiré de Windows Memory Cleaner. Il ne tue jamais d'application, ne leur envoie aucun signal et ne laisse jamais le swap désactivé.

> Projet non officiel, sans lien avec Windows Memory Cleaner. Il ne contient aucun de son code.

<p align="center">
  <img src="docs/screenshot-main.png" width="420" alt="Fenêtre principale de LinMemoryCleaner">
  <img src="docs/screenshot-about.png" width="420" alt="Fenêtre À propos de LinMemoryCleaner">
</p>

## Fonctionnalités

- **Zones de mémoire**, chacune activable ou non :
  - **Compactage de la mémoire :** défragmente la mémoire libre (`vm/compact_memory`)
  - **Pages modifiées :** écrit les pages modifiées sur le disque (`sync`)
  - **Dentries et inodes :** libère le cache dentry/inode récupérable (`drop_caches=2`)
  - **Cache de pages :** libère le cache de fichiers propre (`drop_caches=1`)
  - **Ensemble de travail :** le noyau déplace la mémoire inactive des applications vers le swap (zram ou disque) via `memory.reclaim` de cgroup v2 ; les applications continuent de tourner
  - **Swap :** ramène le swap en RAM, uniquement si cela tient avec une marge de sécurité
- Des processus peuvent être exclus de l'étape ensemble de travail (`gnome-shell` par défaut)
- Optimisation automatique toutes les N heures ou quand la mémoire libre passe sous un pourcentage
- Jauges en direct de la mémoire physique et virtuelle (swap)
- Lancement au démarrage, démarrage réduit, priorité basse, notifications, raccourci dans le menu des applications
- 9 langues d'interface (suit la langue du système, modifiable dans l'application)

## Installation

Téléchargez les paquets depuis la page [Releases](https://github.com/oguzhan-ozi/LinMemoryCleaner/releases/latest).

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
./LinMemoryCleaner-x86_64.AppImage   # nécessite python3, PyGObject, GTK 4 et libadwaita sur le système
```

**Exécuter depuis les sources**

```bash
git clone https://github.com/oguzhan-ozi/LinMemoryCleaner && cd LinMemoryCleaner
python3 bin/linmemorycleaner
```

Dépendances : Python 3, PyGObject + GTK 4 + libadwaita, `pkexec` (polkit). L'étape ensemble de travail nécessite Linux 5.19 ou plus récent avec cgroup v2.

## Utilisation

Choisissez les zones de mémoire et cliquez sur **Optimiser**. La première optimisation demande votre mot de passe une fois (pkexec), car vider les caches nécessite root. Le résultat affiche l'usage de la RAM et du swap avant et après.

## Fonctionnement

La fenêtre tourne avec votre utilisateur. Le travail root est fait par un petit assistant (le même fichier lancé avec `--helper`) que pkexec démarre une fois et qui reste actif jusqu'à la fermeture de la fenêtre. L'ordre est : swap vers la RAM, `sync`, `drop_caches`, ensemble de travail, compactage. Si une étape échoue, les autres s'exécutent quand même.

## Développeur

**Oğuzhan Arslan** · [github.com/oguzhan-ozi](https://github.com/oguzhan-ozi)

## Licence

MIT, voir le fichier [`LICENSE`](LICENSE).
