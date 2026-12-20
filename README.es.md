# LinMemoryCleaner

🌐 **Language / Dil / Langue / Idioma / Sprache / 语言 / 言語 / भाषा**: [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Español](README.es.md) | [Português](README.pt.md) | [Deutsch](README.de.md) | [中文](README.zh.md) | [日本語](README.ja.md) | [हिन्दी](README.hi.md)

Libera RAM en Linux sin cerrar ninguna aplicación. **LinMemoryCleaner** es un limpiador de memoria nativo en Python/GTK4 inspirado en Windows Memory Cleaner. Nunca cierra aplicaciones ni les envía señales, y nunca deja el swap desactivado.

> Proyecto no oficial, sin relación con Windows Memory Cleaner. No contiene nada de su código.

<p align="center">
  <img src="docs/screenshot-main.png" width="420" alt="Ventana principal de LinMemoryCleaner">
  <img src="docs/screenshot-about.png" width="420" alt="Ventana Acerca de de LinMemoryCleaner">
</p>

## Características

- **Áreas de memoria**, cada una se puede activar o desactivar:
  - **Compactación de memoria:** desfragmenta la memoria libre (`vm/compact_memory`)
  - **Páginas modificadas:** escribe las páginas modificadas en el disco (`sync`)
  - **Dentries e inodos:** libera la caché dentry/inode recuperable (`drop_caches=2`)
  - **Caché de páginas:** libera la caché de archivos limpia (`drop_caches=1`)
  - **Conjunto de trabajo:** el kernel mueve la memoria inactiva de las aplicaciones al swap (zram o disco) mediante `memory.reclaim` de cgroup v2; las aplicaciones siguen funcionando
  - **Swap:** devuelve el swap a la RAM, solo cuando cabe con un margen de seguridad
- Se pueden excluir procesos del paso de conjunto de trabajo (`gnome-shell` por defecto)
- Optimización automática cada N horas o cuando la memoria libre baja de un porcentaje
- Indicadores en vivo de memoria física y virtual (swap)
- Inicio con la sesión, inicio minimizado, prioridad baja, notificaciones, acceso directo en el menú de aplicaciones
- 9 idiomas de interfaz (sigue el idioma del sistema, se puede elegir en la aplicación)

## Instalación

Descarga los paquetes desde la página [Releases](https://github.com/oguzhan-ozi/LinMemoryCleaner/releases/latest).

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
./LinMemoryCleaner-x86_64.AppImage   # necesita python3, PyGObject, GTK 4 y libadwaita en el sistema
```

**Ejecutar desde el código fuente**

```bash
git clone https://github.com/oguzhan-ozi/LinMemoryCleaner && cd LinMemoryCleaner
python3 bin/linmemorycleaner
```

Dependencias: Python 3, PyGObject + GTK 4 + libadwaita, `pkexec` (polkit). El paso de conjunto de trabajo necesita Linux 5.19 o posterior con cgroup v2.

## Uso

Elige las áreas de memoria y pulsa **Optimizar**. La primera optimización pide tu contraseña una vez (pkexec), porque vaciar las cachés necesita root. El resultado muestra el uso de RAM y swap antes y después.

## Cómo funciona

La ventana se ejecuta con tu usuario. El trabajo de root lo hace un pequeño asistente (el mismo archivo iniciado con `--helper`) que pkexec inicia una vez y que sigue activo hasta que se cierra la ventana. El orden es: swap a la RAM, `sync`, `drop_caches`, conjunto de trabajo, compactación. Si un paso falla, los demás se ejecutan igualmente.

## Desarrollador

**Oğuzhan Arslan** · [github.com/oguzhan-ozi](https://github.com/oguzhan-ozi)

## Licencia

MIT, consulta el archivo [`LICENSE`](LICENSE).
