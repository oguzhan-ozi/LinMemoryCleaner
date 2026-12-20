#!/usr/bin/env python3
"""LinMemoryCleaner: a Linux memory cleaner inspired by Windows Memory Cleaner (GTK4 + libadwaita).

Never kills or signals applications and never leaves swap disabled.
Root work is done by a helper (this same file, `--helper`) started once through pkexec.
"""
import errno
import json
import os
import subprocess
import sys
import threading
import time

__version__ = "1.0.0"
APP_ID = "io.github.linmemorycleaner"
AUTHOR, AUTHOR_URL = "Oğuzhan Arslan", "https://github.com/oguzhan-ozi"
REPO_URL = "https://github.com/oguzhan-ozi/LinMemoryCleaner"
SELF = os.path.abspath(__file__)
APPIMAGE = os.environ.get("APPIMAGE")  # set by the AppImage runtime; SELF then sits in a mount that root cannot read
CONF = os.path.expanduser("~/.config/linmemorycleaner/config.json")
AREAS = ["compact", "dirty", "dentry", "pagecache", "workingset", "swap"]

# ───────────────────────── root side: the actual cleaning ─────────────────────────

def meminfo():
    d = {}
    for line in open("/proc/meminfo"):
        k, v = line.split(":")
        d[k] = int(v.split()[0])  # kB
    return d


def _write(path, val):
    with open(path, "w") as f:
        f.write(val)


def clean_swap(log):
    """Cycle each swap device off/on, only when its content fits in free RAM. Always re-enables it."""
    for line in list(open("/proc/swaps"))[1:]:
        dev, _typ, _size, used, prio = line.split()[:5]
        used = int(used)
        m = meminfo()
        margin = max(1024 * 1024, m["MemTotal"] // 10)  # keep >=1 GiB / 10% free after pulling swap back
        if used == 0:
            continue
        if used > m["MemAvailable"] - margin:
            log.append(f"swap {dev}: skipped, not enough free RAM ({used // 1024} MB in swap)")
            continue
        subprocess.run(["swapoff", dev], check=True, capture_output=True, text=True)
        r = subprocess.run(["swapon", "-p", prio, dev], capture_output=True, text=True)
        if r.returncode:  # one retry, then shout: swap must not stay off
            r = subprocess.run(["swapon", "-p", prio, dev], capture_output=True, text=True)
            if r.returncode:
                raise RuntimeError(f"WARNING: swap {dev} could not be re-enabled: {r.stderr.strip()}")
        log.append(f"swap {dev}: {used // 1024} MB moved back to RAM")


CGROOT = "/sys/fs/cgroup"


def reclaim_all(exclude, log):
    """Working set: ask the kernel to push every app's memory (anon + shmem + cache) out to swap/disk
    via cgroup v2 memory.reclaim (5.19+). Nothing is killed; pages fault back in on use.
    Works the same for zram and disk swap. A cgroup holding an excluded process is skipped."""
    n = freed = 0
    for d, subdirs, files in os.walk(CGROOT):
        if subdirs or "memory.reclaim" not in files:
            continue  # only leaf cgroups hold processes
        names = set()
        for pid in open(f"{d}/cgroup.procs").read().split():
            try:
                names.add(open(f"/proc/{pid}/comm").read().strip())
            except OSError:
                pass
        cur = int(open(f"{d}/memory.current").read())
        if names & exclude or cur < 16 << 20:
            continue
        for arg in (f"{cur} swappiness=200", str(cur)):  # swappiness= needs a newer kernel; fall back without
            try:
                _write(f"{d}/memory.reclaim", arg)
                break
            except OSError as e:
                if e.errno != errno.EINVAL:  # EAGAIN just means "less than asked was reclaimable"
                    break
        freed += max(cur - int(open(f"{d}/memory.current").read()), 0)
        n += 1
    if not n:
        raise RuntimeError("no cgroup memory.reclaim found (needs cgroup v2, kernel 5.19+)")
    log.append(f"working set: {n} cgroups, {freed >> 20} MB reclaimed")


def optimize(req):
    areas = [a for a in req.get("areas", []) if a in AREAS]
    exclude = {str(x) for x in req.get("exclude", [])}
    if req.get("low"):
        os.setpriority(os.PRIO_PROCESS, 0, 19)
    else:
        os.setpriority(os.PRIO_PROCESS, 0, 0)
    before, log, errors = meminfo(), [], []

    def step(name, fn):
        try:
            fn()
        except Exception as e:  # one failing area must not stop the others
            errors.append(f"{name}: {getattr(e, 'stderr', '') or e}")

    # order matters: swap pulled back first, caches dropped, then the working set pushed out, compaction last
    if "swap" in areas:
        step("swap", lambda: clean_swap(log))
    if "dirty" in areas or "pagecache" in areas:
        step("sync", os.sync)  # drop_caches only drops clean pages
    bits = ("pagecache" in areas) + 2 * ("dentry" in areas)
    if bits:
        step("drop_caches", lambda: _write("/proc/sys/vm/drop_caches", str(bits)))
    if "workingset" in areas:
        step("workingset", lambda: reclaim_all(exclude, log))
    if "compact" in areas:
        step("compact", lambda: _write("/proc/sys/vm/compact_memory", "1"))
    return {"before": before, "after": meminfo(), "log": log, "errors": errors}


def helper_main():
    print("ready", flush=True)
    for line in sys.stdin:
        try:
            out = optimize(json.loads(line))
        except Exception as e:
            out = {"fatal": str(e)}
        print(json.dumps(out), flush=True)


# ───────────────────────────────── GUI side ─────────────────────────────────

DEFAULTS = dict(
    lang="auto", font=1.0,
    close_after=False, shortcut=False, low=False, startup=False, notif=True, virtual=True, minimized=False,
    areas=dict(compact=True, dirty=True, dentry=True, pagecache=True, workingset=True, swap=True),
    exclude=["gnome-shell"], every=0, below=0,
)


def load_conf():
    c = json.loads(json.dumps(DEFAULTS))
    try:
        saved = json.load(open(CONF))
        c.update({k: v for k, v in saved.items() if k in c and k != "areas"})
        c["areas"].update(saved.get("areas", {}))
    except (OSError, ValueError):
        pass
    return c


def fmt_kb(kb):
    return f"{kb / 1048576:.1f} GB" if abs(kb) >= 1048576 else f"{kb / 1024:.0f} MB"


def process_names():
    out = set()
    for e in os.listdir("/proc"):
        if e.isdigit():
            try:
                out.add(open(f"/proc/{e}/comm").read().strip())
            except OSError:
                pass
    return sorted(out, key=str.lower)


def launch_cmd():
    return [APPIMAGE] if APPIMAGE else [sys.executable, SELF]


def desktop_entry(path, enable, extra=""):
    if not enable:
        return os.path.exists(path) and os.remove(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write("[Desktop Entry]\nType=Application\nName=LinMemoryCleaner\nComment=Free up RAM without closing apps\n"
                f"Exec={' '.join(launch_cmd())}{extra}\nIcon=linmemorycleaner\nCategories=System;Monitor;\n"
                f"StartupWMClass={APP_ID}\n")


def gui_main():
    import gi
    gi.require_version("Gtk", "4.0")
    gi.require_version("Adw", "1")
    from gi.repository import Adw, GLib, Gtk

    import i18n

    css = Gtk.CssProvider()
    fontcss = Gtk.CssProvider()
    CSS = """
    .card { background: alpha(@window_fg_color, 0.06); border-radius: 8px; padding: 10px 12px; }
    .sect { font-weight: 800; opacity: .75; margin: 2px 0 0 2px; }
    .ram-bar trough { background: #1f9d4a; min-height: 9px; border-radius: 0; }
    .ram-bar progress { background: #e3421a; min-height: 9px; border-radius: 0; }
    .used { color: #ff6a3d; } .freec { color: #36c764; }
    .optimize { padding: 9px; font-weight: 600; }
    """
    css.load_from_string(CSS)
    Gtk.Window.set_default_icon_name("linmemorycleaner")

    class Win(Adw.ApplicationWindow):
        def __init__(self, app):
            super().__init__(application=app, title="LinMemoryCleaner", default_width=700)
            self.c = load_conf()
            self.tx, self.helper, self.busy, self.last_run = [], None, False, time.time()
            self.save_ok = self.relabeling = False
            src_data = os.path.join(os.path.dirname(SELF), "..", "data")  # icon when run from the source tree
            if os.path.isdir(src_data):
                Gtk.IconTheme.get_for_display(self.get_display()).add_search_path(src_data)
            Gtk.StyleContext.add_provider_for_display(self.get_display(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
            Gtk.StyleContext.add_provider_for_display(self.get_display(), fontcss, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 1)
            self.build()
            self.set_font(self.c["font"])
            self.apply_lang()
            self.save_ok = True
            self.refresh()
            GLib.timeout_add_seconds(1, self.refresh)
            GLib.timeout_add_seconds(30, self.auto_tick)
            self.connect("close-request", self.on_close)
            if self.c["low"]:
                os.setpriority(os.PRIO_PROCESS, 0, 10)

        # ---- helpers
        def T(self, k, *a):
            return i18n.STR[i18n.resolve(self.c["lang"])][k].format(*a)

        def save(self):
            if self.save_ok:
                os.makedirs(os.path.dirname(CONF), exist_ok=True)
                json.dump(self.c, open(CONF, "w"), indent=1)

        def label(self, key, cls=None, tip=None):
            l = Gtk.Label(xalign=0)
            if cls:
                l.add_css_class(cls)
            self.tx.append((lambda l=l, key=key: (l.set_label(self.T(key)), tip and l.set_tooltip_text(self.T(tip)))))
            return l

        def check(self, key, cfg, tip=None, on=None):
            b = Gtk.CheckButton()
            b.set_active(cfg[key])
            def toggled(w):
                cfg[key] = w.get_active()
                self.save()
                on and on(w.get_active())
            b.connect("toggled", toggled)
            self.tx.append((lambda: (b.set_label(self.T(key)), tip and b.set_tooltip_text(self.T(tip)))))
            return b

        def card(self, title, *rows, expand=False):
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, vexpand=expand)
            box.append(self.label(title, "sect"))
            inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6, vexpand=expand)
            inner.add_css_class("card")
            for r in rows:
                inner.append(r)
            box.append(inner)
            return box

        def set_font(self, scale):
            fontcss.load_from_string(f"window label, window button, window checkbutton, window dropdown "
                                     f"{{ font-size: {scale * 100:.0f}%; }}")

        # ---- layout
        def build(self):
            c = self.c
            codes = list(i18n.LANGS)  # dropdown row 0 is "system default", the rest follow LANGS
            self.langs = Gtk.StringList.new([""] + list(i18n.LANGS.values()))
            lang = self.lang_dd = Gtk.DropDown.new(self.langs, None)
            lang.set_selected(codes.index(c["lang"]) + 1 if c["lang"] in codes else 0)
            lang.set_halign(Gtk.Align.START)
            def lang_changed(w, _):
                if not self.relabeling:
                    c["lang"] = codes[w.get_selected() - 1] if w.get_selected() else "auto"
                    self.save(); self.apply_lang()
            lang.connect("notify::selected", lang_changed)
            font = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0.8, 1.5, 0.05)
            font.set_value(c["font"]); font.set_draw_value(False); font.set_size_request(110, -1)
            font.connect("value-changed", lambda w: (c.update(font=round(w.get_value(), 2)), self.set_font(c["font"]), self.save()))
            frow = Gtk.Box(spacing=10)
            frow.append(Gtk.Label(label="aA")); frow.append(font)

            settings = self.card(
                "settings", lang, frow,
                self.check("close_after", c),
                self.check("shortcut", c, on=lambda v: desktop_entry(os.path.expanduser(f"~/.local/share/applications/{APP_ID}.desktop"), v)),
                self.check("low", c),
                self.check("startup", c, on=self.set_autostart),
                self.check("notif", c),
                self.check("virtual", c, on=lambda v: self.swap_box.set_visible(v)),
                self.check("minimized", c, on=lambda v: self.set_autostart(c["startup"])),
            )
            areas = self.card("areas", *[self.check(a, c["areas"], tip="tip_" + a) for a in AREAS])

            # excluded processes
            self.names = Gtk.StringList.new(process_names())
            self.dd = Gtk.DropDown.new(self.names, None)
            self.dd.set_enable_search(True); self.dd.set_hexpand(True)
            press = Gtk.GestureClick(propagation_phase=Gtk.PropagationPhase.CAPTURE)
            press.connect("pressed", lambda *a: self.names.splice(0, self.names.get_n_items(), process_names()))
            self.dd.add_controller(press)
            add = Gtk.Button(label="+")
            add.connect("clicked", self.add_excluded)
            arow = Gtk.Box(spacing=6); arow.append(self.dd); arow.append(add)
            self.exl = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2, vexpand=True)
            sc = Gtk.ScrolledWindow(vexpand=True, min_content_height=110); sc.set_child(self.exl)
            self.rebuild_excluded()
            excluded = self.card("excluded", sc, arow, expand=True)
            self.tx.append(lambda: excluded.set_tooltip_text(self.T("excluded_tip")))

            self.every_l, self.below_l = Gtk.Label(xalign=0), Gtk.Label(xalign=0)
            self.every_s = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 24, 1)
            self.below_s = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 99, 1)
            for s, k in ((self.every_s, "every"), (self.below_s, "below")):
                s.set_draw_value(False); s.set_value(c[k])
                s.connect("value-changed", self.on_auto, k)
            auto = self.card("auto", self.every_l, self.every_s, self.below_l, self.below_s)

            cols = Gtk.Box(spacing=12, homogeneous=True)
            left = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
            left.append(settings); left.append(areas)
            right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
            right.append(excluded); right.append(auto)
            cols.append(left); cols.append(right)

            # memory bars
            def bar():
                pb = Gtk.ProgressBar(); pb.add_css_class("ram-bar")
                u, f = Gtk.Label(xalign=0, hexpand=True, use_markup=True), Gtk.Label(xalign=1, use_markup=True)
                row = Gtk.Box(); row.append(u); row.append(f)
                return pb, u, f, row
            self.pb, self.pu, self.pf, prow = bar()
            self.phys_t = Gtk.Label(xalign=0, css_classes=["sect"])
            phys = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6, css_classes=["card"])
            phys.append(self.phys_t); phys.append(self.pb); phys.append(prow)
            self.sb, self.su, self.sf, srow = bar()
            self.virt_t = Gtk.Label(xalign=0, css_classes=["sect"])
            self.swap_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6, css_classes=["card"], visible=c["virtual"])
            self.swap_box.append(self.virt_t); self.swap_box.append(self.sb); self.swap_box.append(srow)

            self.status = Gtk.Label(xalign=0, wrap=True, css_classes=["dim-label"])
            self.btn = Gtk.Button(css_classes=["optimize"])
            self.btn.connect("clicked", lambda *_: self.run_optimize())
            self.tx.append(lambda: self.btn.set_label(self.T("optimizing" if self.busy else "optimize")))

            root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, margin_top=12, margin_bottom=12, margin_start=12, margin_end=12)
            for w in (cols, phys, self.swap_box, self.status, self.btn):
                root.append(w)
            bar = Adw.HeaderBar()
            about = Gtk.Button(icon_name="help-about-symbolic")
            about.connect("clicked", lambda *_: self.show_about())
            self.tx.append(lambda: about.set_tooltip_text(self.T("about")))
            bar.pack_end(about)
            tv = Adw.ToolbarView(); tv.add_top_bar(bar); tv.set_content(root)
            self.set_content(tv)

        def show_about(self):
            info = dict(application_name="LinMemoryCleaner", application_icon="linmemorycleaner", version=__version__,
                        developer_name=AUTHOR, developers=[f"{AUTHOR} {AUTHOR_URL}"], website=AUTHOR_URL,
                        issue_url=REPO_URL + "/issues", comments=self.T("about_desc"),
                        license_type=Gtk.License.MIT_X11, copyright=f"© 2026 {AUTHOR}")
            if hasattr(Adw, "AboutDialog"):  # libadwaita >= 1.5
                Adw.AboutDialog(**info).present(self)
            else:
                Adw.AboutWindow(transient_for=self, **info).present()

        def apply_lang(self):
            self.relabeling = True  # replacing row 0 moves the dropdown selection; do not treat it as a user choice
            sel = self.lang_dd.get_selected()
            self.langs.splice(0, 1, [self.T("auto_lang")])
            self.lang_dd.set_selected(sel)
            self.relabeling = False
            for f in self.tx:
                f()
            self.update_auto_labels()
            self.refresh()

        # ---- excluded processes
        def rebuild_excluded(self):
            while (ch := self.exl.get_first_child()):
                self.exl.remove(ch)
            for n in self.c["exclude"]:
                row = Gtk.Box(spacing=6)
                row.append(Gtk.Label(label=n, xalign=0, hexpand=True))
                x = Gtk.Button(icon_name="window-close-symbolic", css_classes=["flat", "circular"])
                x.connect("clicked", lambda _b, n=n: (self.c["exclude"].remove(n), self.save(), self.rebuild_excluded()))
                row.append(x); self.exl.append(row)

        def add_excluded(self, _b):
            it = self.dd.get_selected_item()
            if it and it.get_string() not in self.c["exclude"]:
                self.c["exclude"].append(it.get_string()); self.save(); self.rebuild_excluded()

        # ---- auto optimization
        def update_auto_labels(self):
            e, b = int(self.every_s.get_value()), int(self.below_s.get_value())
            self.every_l.set_label(self.T("every", e) + ("" if e else f" ({self.T('off').lower()})"))
            self.below_l.set_label(self.T("below", b) + ("" if b else f" ({self.T('off').lower()})"))

        def on_auto(self, s, key):
            self.c[key] = int(s.get_value()); self.save(); self.update_auto_labels()
            if self.c[key]:  # ask for root once now, so auto runs never pop a password prompt
                threading.Thread(target=self.ensure_helper, daemon=True).start()

        def auto_tick(self):
            if self.busy or not (self.helper_alive() or os.geteuid() == 0):
                return True
            m = meminfo()
            low = self.c["below"] and m["MemAvailable"] * 100 < self.c["below"] * m["MemTotal"]
            due = self.c["every"] and time.time() - self.last_run >= self.c["every"] * 3600
            if (due or low) and time.time() - self.last_run >= 120:  # cooldown so "low" can't loop
                self.run_optimize(auto=True)
            return True

        # ---- privileged work
        def helper_alive(self):
            return self.helper is not None and self.helper.poll() is None

        def ensure_helper(self):
            if os.geteuid() == 0 or self.helper_alive():
                return True
            self.helper = subprocess.Popen(["pkexec", *launch_cmd(), "--helper"], stdin=subprocess.PIPE,
                                           stdout=subprocess.PIPE, text=True)
            if self.helper.stdout.readline().strip() == "ready":
                return True
            self.helper = None
            return False

        def run_optimize(self, auto=False):
            if self.busy:
                return
            self.busy = True
            self.btn.set_sensitive(False); self.btn.set_label(self.T("optimizing"))
            req = dict(areas=[a for a in AREAS if self.c["areas"][a]], exclude=self.c["exclude"], low=self.c["low"])
            threading.Thread(target=self.work, args=(req,), daemon=True).start()

        def work(self, req):
            res = err = None
            try:
                if os.geteuid() == 0:
                    res = optimize(req)
                elif not self.ensure_helper():
                    err = self.T("authfail")
                else:
                    self.helper.stdin.write(json.dumps(req) + "\n"); self.helper.stdin.flush()
                    line = self.helper.stdout.readline()
                    res = json.loads(line) if line else None
                    err = err or (None if res else "helper exited")
                    if res and "fatal" in res:
                        err, res = res["fatal"], None
            except Exception as e:
                err = str(e)
            GLib.idle_add(self.done, res, err)

        def done(self, res, err):
            self.busy = False; self.last_run = time.time()
            self.btn.set_sensitive(True); self.btn.set_label(self.T("optimize"))
            if err:
                self.status.set_label(err); return
            b, a = res["before"], res["after"]
            used = lambda m: m["MemTotal"] - m["MemAvailable"]  # same figure the meter shows
            msg = self.T("done", fmt_kb(used(b)), fmt_kb(used(a)), fmt_kb(b["SwapTotal"] - b["SwapFree"]), fmt_kb(a["SwapTotal"] - a["SwapFree"]))
            notes = res["errors"] + res["log"]
            if res["errors"]:
                msg = self.T("warn") + ": " + "; ".join(res["errors"])
            self.status.set_label(msg); self.status.set_tooltip_text("\n".join(notes) or None)
            if self.c["notif"]:
                subprocess.Popen(["notify-send", "-i", "linmemorycleaner", "LinMemoryCleaner", msg],
                                 stderr=subprocess.DEVNULL)
            if self.c["close_after"] and not res["errors"]:
                self.close()
            self.refresh()

        # ---- meters
        def refresh(self):
            m = meminfo()
            def fill(pb, u, f, total, free):
                used = total - free
                pb.set_fraction(used / total if total else 0)
                p = used * 100 / total if total else 0
                u.set_markup(f'<span foreground="#ff6a3d">■</span> {self.T("used")} | {fmt_kb(used)} ({p:.0f}%)')
                f.set_markup(f'{self.T("free")} | {fmt_kb(free)} ({100 - p:.0f}%) <span foreground="#36c764">■</span>')
            fill(self.pb, self.pu, self.pf, m["MemTotal"], m["MemAvailable"])
            fill(self.sb, self.su, self.sf, m["SwapTotal"], m["SwapFree"])
            self.phys_t.set_label(self.T("phys", round(m["MemTotal"] / 1048576)).upper())
            self.virt_t.set_label(self.T("virt", round(m["SwapTotal"] / 1048576)).upper())
            self.swap_box.set_visible(self.c["virtual"] and m["SwapTotal"] > 0)
            return True

        def set_autostart(self, on):
            desktop_entry(os.path.expanduser(f"~/.config/autostart/{APP_ID}.desktop"), on,
                          " --minimized" if self.c["minimized"] else "")

        def on_close(self, *_):
            if self.helper_alive():
                self.helper.stdin.close()  # helper exits at EOF
            return False

    class App(Adw.Application):
        def __init__(self):
            super().__init__(application_id=APP_ID)
            self.connect("activate", self.on_activate)

        def on_activate(self, _a):
            w = self.props.active_window or Win(self)
            w.present()
            if "--minimized" in sys.argv:
                w.minimize()

    return App().run([sys.argv[0]])


if __name__ == "__main__":
    helper_main() if "--helper" in sys.argv else sys.exit(gui_main())
