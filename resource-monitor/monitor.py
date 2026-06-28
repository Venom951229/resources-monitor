#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Monitor de Recursos - Fedora 44 / GNOME 50
Widget flotante con temas y transparencia.
Muestra uso de CPU, RAM y velocidad de red.
"""

import gi
gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
from gi.repository import Gtk, Gdk, GLib

import psutil
import json
import os
import time
import signal
import subprocess
import sys
import fcntl

# ─── Constants ───────────────────────────────────────────────────────────────

CONFIG_DIR = os.path.expanduser("~/.config/resource-monitor")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")

DEFAULT_CONFIG = {
    "theme": "auto",
    "opacity": 0.85,
    "width": 270,
    "x": None,
    "y": None,
}

# ─── CSS Themes ──────────────────────────────────────────────────────────────

THEMES = {
    "claro": """
#main-box {
    background-color: rgba(255, 255, 255, 0.92);
    border: 1px solid #ddd;
    border-radius: 12px;
}
.stat-label {
    color: #666;
    font-size: 11px;
    font-weight: bold;
    min-width: 32px;
}
.stat-value {
    color: #333;
    font-size: 12px;
    font-weight: bold;
    min-width: 44px;
}
progressbar trough {
    background-color: #eee;
    border-radius: 5px;
    min-height: 7px;
    border: none;
    padding: 0;
}
progressbar trough progress {
    background-color: #2196F3;
    border-radius: 5px;
}
#ram-progress trough progress { background-color: #4CAF50; }
.net-down { color: #1976D2; font-size: 11px; font-weight: 600; }
.net-up { color: #F57C00; font-size: 11px; font-weight: 600; }
.settings-btn {
    color: #999;
    background: transparent;
    border: none;
    font-size: 11px;
    padding: 2px 6px;
}
.settings-btn:hover { color: #333; }
scale slider {
    background-color: #666;
    border: none;
    border-radius: 8px;
    min-width: 13px;
    min-height: 13px;
    margin-top: -5px;
    margin-bottom: -5px;
}
scale trough {
    background-color: #ddd;
    border-radius: 4px;
    min-height: 4px;
}
scale trough highlight {
    background-color: #2196F3;
    border-radius: 4px;
}
.opacity-icon { color: #bbb; font-size: 13px; }
""",
    "oscuro": """
#main-box {
    background-color: rgba(30, 30, 30, 0.92);
    border: 1px solid #444;
    border-radius: 12px;
}
.stat-label {
    color: #aaa;
    font-size: 11px;
    font-weight: bold;
    min-width: 32px;
}
.stat-value {
    color: #fff;
    font-size: 12px;
    font-weight: bold;
    min-width: 44px;
}
progressbar trough {
    background-color: #444;
    border-radius: 5px;
    min-height: 7px;
    border: none;
    padding: 0;
}
progressbar trough progress {
    background-color: #42A5F5;
    border-radius: 5px;
}
#ram-progress trough progress { background-color: #66BB6A; }
.net-down { color: #42A5F5; font-size: 11px; font-weight: 600; }
.net-up { color: #FFA726; font-size: 11px; font-weight: 600; }
.settings-btn {
    color: #777;
    background: transparent;
    border: none;
    font-size: 11px;
    padding: 2px 6px;
}
.settings-btn:hover { color: #fff; }
scale slider {
    background-color: #aaa;
    border: none;
    border-radius: 8px;
    min-width: 13px;
    min-height: 13px;
    margin-top: -5px;
    margin-bottom: -5px;
}
scale trough {
    background-color: #555;
    border-radius: 4px;
    min-height: 4px;
}
scale trough highlight {
    background-color: #42A5F5;
    border-radius: 4px;
}
.opacity-icon { color: #666; font-size: 13px; }
""",
    "liquid-glass": """
#main-box {
    background-color: rgba(255, 255, 255, 0.10);
    border: 1px solid rgba(255, 255, 255, 0.20);
    border-radius: 18px;
}
.stat-label {
    color: rgba(255, 255, 255, 0.7);
    font-size: 11px;
    font-weight: 600;
    min-width: 32px;
}
.stat-value {
    color: #fff;
    font-size: 12px;
    font-weight: 700;
    min-width: 44px;
}
progressbar trough {
    background-color: rgba(255, 255, 255, 0.12);
    border-radius: 6px;
    min-height: 8px;
    border: none;
    padding: 0;
}
progressbar trough progress {
    background: linear-gradient(90deg, #00c8ff, #0096ff);
    border-radius: 6px;
}
#ram-progress trough progress {
    background: linear-gradient(90deg, #64ff96, #32c864);
    border-radius: 6px;
}
.net-down { color: #00c8ff; font-size: 11px; font-weight: 600; }
.net-up { color: #ffb432; font-size: 11px; font-weight: 600; }
.settings-btn {
    color: rgba(255, 255, 255, 0.5);
    background: transparent;
    border: none;
    font-size: 11px;
    padding: 2px 6px;
}
.settings-btn:hover { color: rgba(255, 255, 255, 0.9); }
scale slider {
    background-color: rgba(255, 255, 255, 0.8);
    border: none;
    border-radius: 8px;
    min-width: 13px;
    min-height: 13px;
    margin-top: -5px;
    margin-bottom: -5px;
}
scale trough {
    background-color: rgba(255, 255, 255, 0.15);
    border-radius: 4px;
    min-height: 4px;
}
scale trough highlight {
    background: linear-gradient(90deg, #00c8ff, #0096ff);
    border-radius: 4px;
}
.opacity-icon { color: rgba(255, 255, 255, 0.4); font-size: 13px; }
""",
    "material-you": """
#main-box {
    background-color: #FFFBFE;
    border: none;
    border-radius: 16px;
}
.stat-label {
    color: #6750A4;
    font-size: 11px;
    font-weight: 600;
    min-width: 32px;
}
.stat-value {
    color: #1C1B1F;
    font-size: 12px;
    font-weight: 700;
    min-width: 44px;
}
progressbar trough {
    background-color: #E7E0EC;
    border-radius: 5px;
    min-height: 7px;
    border: none;
    padding: 0;
}
progressbar trough progress {
    background-color: #1A73E8;
    border-radius: 5px;
}
#ram-progress trough progress { background-color: #E84393; }
.net-down { color: #1A73E8; font-size: 11px; font-weight: 600; }
.net-up { color: #E84393; font-size: 11px; font-weight: 600; }
.settings-btn {
    color: #CAC4D0;
    background: transparent;
    border: none;
    font-size: 11px;
    padding: 2px 6px;
}
.settings-btn:hover { color: #6750A4; }
scale slider {
    background-color: #6750A4;
    border: none;
    border-radius: 8px;
    min-width: 13px;
    min-height: 13px;
    margin-top: -5px;
    margin-bottom: -5px;
}
scale trough {
    background-color: #E7E0EC;
    border-radius: 4px;
    min-height: 4px;
}
scale trough highlight {
    background-color: #6750A4;
    border-radius: 4px;
}
.opacity-icon { color: #CAC4D0; font-size: 13px; }
""",
    "material-you-dark": """
#main-box {
    background-color: #1C1B1F;
    border: 1px solid #2B2930;
    border-radius: 16px;
}
.stat-label {
    color: #CAC4D0;
    font-size: 11px;
    font-weight: 600;
    min-width: 32px;
}
.stat-value {
    color: #E6E1E5;
    font-size: 12px;
    font-weight: 700;
    min-width: 44px;
}
progressbar trough {
    background-color: #2B2930;
    border-radius: 5px;
    min-height: 7px;
    border: none;
    padding: 0;
}
progressbar trough progress {
    background-color: #8AB4F8;
    border-radius: 5px;
}
#ram-progress trough progress { background-color: #F28B82; }
.net-down { color: #8AB4F8; font-size: 11px; font-weight: 600; }
.net-up { color: #F28B82; font-size: 11px; font-weight: 600; }
.settings-btn {
    color: #938F99;
    background: transparent;
    border: none;
    font-size: 11px;
    padding: 2px 6px;
}
.settings-btn:hover { color: #E6E1E5; }
scale slider {
    background-color: #D0BCFF;
    border: none;
    border-radius: 8px;
    min-width: 13px;
    min-height: 13px;
    margin-top: -5px;
    margin-bottom: -5px;
}
scale trough {
    background-color: #2B2930;
    border-radius: 4px;
    min-height: 4px;
}
scale trough highlight {
    background-color: #D0BCFF;
    border-radius: 4px;
}
.opacity-icon { color: #938F99; font-size: 13px; }
""",
}

# ─── Helpers ─────────────────────────────────────────────────────────────────

def _get_system_dark() -> bool:
    try:
        s = Gtk.Settings.get_default()
        return bool(s.get_property("gtk-application-prefer-dark-theme")) if s else False
    except Exception:
        return False


def _resolve_theme(config_theme: str) -> str:
    if config_theme == "auto":
        return "oscuro" if _get_system_dark() else "claro"
    if config_theme == "material-you":
        return "material-you-dark" if _get_system_dark() else "material-you"
    return config_theme


def _format_speed(bps: float) -> str:
    if bps >= 1_000_000:
        return f"{bps/1_000_000:.1f} MB/s"
    if bps >= 1_000:
        return f"{bps/1_000:.1f} KB/s"
    return f"{bps:.0f} B/s"


def _check_fullscreen_x11() -> bool:
    """Check if the active X11 window is fullscreen."""
    try:
        r = subprocess.run(
            ["xprop", "-root", "_NET_ACTIVE_WINDOW"],
            capture_output=True, text=True, timeout=1,
        )
        if r.returncode != 0:
            return False
        parts = r.stdout.strip().split()
        if not parts:
            return False
        active_id = parts[-1]
        if active_id in ("0x0", "none"):
            return False
        r = subprocess.run(
            ["xprop", "-id", active_id, "_NET_WM_STATE"],
            capture_output=True, text=True, timeout=1,
        )
        return "_NET_WM_STATE_FULLSCREEN" in r.stdout
    except Exception:
        return False


class NetworkStats:
    """Tracks network throughput."""

    def __init__(self):
        self.down: float = 0.0
        self.up: float = 0.0
        net = psutil.net_io_counters()
        self._prev_recv = net.bytes_recv
        self._prev_sent = net.bytes_sent
        self._prev_time = time.monotonic()

    def refresh(self):
        net = psutil.net_io_counters()
        now = time.monotonic()
        elapsed = now - self._prev_time
        if elapsed > 0:
            self.down = max(0, (net.bytes_recv - self._prev_recv) / elapsed)
            self.up = max(0, (net.bytes_sent - self._prev_sent) / elapsed)
        self._prev_recv = net.bytes_recv
        self._prev_sent = net.bytes_sent
        self._prev_time = now


# ─── Application ─────────────────────────────────────────────────────────────

class ResourceMonitorApp:
    """Main application window."""

    def __init__(self):
        self.config = self._load_config()
        self.css_provider = Gtk.CssProvider()
        self.net_stats = NetworkStats()
        self._save_pos_pending = False

        self._build_window()
        self._build_ui()
        self._apply_theme(self.config.get("theme", "auto"))

        if self.config.get("x") is not None and self.config.get("y") is not None:
            self.window.move(self.config["x"], self.config["y"])
        else:
            self.window.set_position(Gtk.WindowPosition.CENTER)

        self.window.show_all()

        GLib.timeout_add(1000, self._tick_stats)
        GLib.timeout_add(2000, self._tick_fullscreen)

    # ── window ───────────────────────────────────────────────────────────────

    def _build_window(self):
        self.window = Gtk.Window.new(Gtk.WindowType.TOPLEVEL)
        self.window.set_title("Monitor de Recursos")
        self.window.set_decorated(False)
        self.window.set_keep_above(True)
        self.window.set_skip_taskbar_hint(True)
        self.window.set_skip_pager_hint(True)
        self.window.set_app_paintable(True)
        self.window.set_resizable(False)
        self.window.set_default_size(self.config.get("width", 270), -1)
        self.window.set_opacity(self.config.get("opacity", 0.85))

        screen = self.window.get_screen()
        visual = screen.get_rgba_visual()
        if visual:
            self.window.set_visual(visual)

        self.window.connect("destroy", lambda *_: Gtk.main_quit())
        self.window.connect("draw", self._on_draw)
        self.window.connect("button-press-event", self._on_button_press)
        self.window.connect("button-release-event", self._on_button_release)
        self.window.connect("motion-notify-event", self._on_motion)
        self.window.add_events(
            Gdk.EventMask.BUTTON_PRESS_MASK
            | Gdk.EventMask.BUTTON_RELEASE_MASK
            | Gdk.EventMask.POINTER_MOTION_MASK
        )

        try:
            gtk_settings = Gtk.Settings.get_default()
            if gtk_settings:
                gtk_settings.connect(
                    "notify::gtk-application-prefer-dark-theme",
                    self._on_system_theme_change,
                )
        except Exception:
            pass

    # ── ui ───────────────────────────────────────────────────────────────────

    def _build_ui(self):
        self.main_box = Gtk.Box.new(Gtk.Orientation.VERTICAL, 3)
        self.main_box.set_name("main-box")
        self.main_box.set_margin_top(10)
        self.main_box.set_margin_bottom(8)
        self.main_box.set_margin_start(12)
        self.main_box.set_margin_end(12)

        # ── CPU ──
        cpu_box = Gtk.Box.new(Gtk.Orientation.HORIZONTAL, 6)
        cpu_lbl = Gtk.Label.new("CPU")
        cpu_lbl.get_style_context().add_class("stat-label")
        cpu_lbl.set_xalign(0)

        self.cpu_progress = Gtk.ProgressBar()
        self.cpu_progress.set_show_text(False)
        self.cpu_progress.set_size_request(-1, -1)
        self.cpu_progress.set_valign(Gtk.Align.CENTER)

        self.cpu_val = Gtk.Label.new("0%")
        self.cpu_val.get_style_context().add_class("stat-value")
        self.cpu_val.set_xalign(1)

        cpu_box.pack_start(cpu_lbl, False, False, 0)
        cpu_box.pack_start(self.cpu_progress, True, True, 0)
        cpu_box.pack_start(self.cpu_val, False, False, 0)

        # ── RAM ──
        ram_box = Gtk.Box.new(Gtk.Orientation.HORIZONTAL, 6)
        ram_lbl = Gtk.Label.new("RAM")
        ram_lbl.get_style_context().add_class("stat-label")
        ram_lbl.set_xalign(0)

        self.ram_progress = Gtk.ProgressBar()
        self.ram_progress.set_show_text(False)
        self.ram_progress.set_size_request(-1, -1)
        self.ram_progress.set_valign(Gtk.Align.CENTER)
        self.ram_progress.set_name("ram-progress")

        self.ram_val = Gtk.Label.new("0%")
        self.ram_val.get_style_context().add_class("stat-value")
        self.ram_val.set_xalign(1)

        ram_box.pack_start(ram_lbl, False, False, 0)
        ram_box.pack_start(self.ram_progress, True, True, 0)
        ram_box.pack_start(self.ram_val, False, False, 0)

        # ── Network ──
        net_box = Gtk.Box.new(Gtk.Orientation.HORIZONTAL, 2)

        self.down_label = Gtk.Label.new("\u25bc 0 B/s")
        self.down_label.get_style_context().add_class("net-down")
        self.down_label.set_xalign(0)

        net_spacer = Gtk.Label.new("")

        self.up_label = Gtk.Label.new("\u25b2 0 B/s")
        self.up_label.get_style_context().add_class("net-up")
        self.up_label.set_xalign(1)

        net_box.pack_start(self.down_label, False, True, 0)
        net_box.pack_start(net_spacer, True, True, 0)
        net_box.pack_end(self.up_label, False, True, 0)

        # ── Settings ──
        settings_box = Gtk.Box.new(Gtk.Orientation.HORIZONTAL, 4)
        settings_box.set_margin_top(4)

        self.theme_btn = Gtk.Button.new_with_label("Tema")
        self.theme_btn.get_style_context().add_class("settings-btn")
        self.theme_btn.set_relief(Gtk.ReliefStyle.NONE)
        self.theme_btn.set_can_focus(False)
        self.theme_btn.connect("clicked", self._show_theme_menu)

        opacity_icon = Gtk.Label.new("\u25d0")
        opacity_icon.get_style_context().add_class("opacity-icon")

        self.opacity_scale = Gtk.Scale.new_with_range(
            Gtk.Orientation.HORIZONTAL, 0.25, 1.0, 0.05,
        )
        self.opacity_scale.set_size_request(85, -1)
        self.opacity_scale.set_value(self.config.get("opacity", 0.85))
        self.opacity_scale.set_draw_value(False)
        self.opacity_scale.set_can_focus(False)
        self.opacity_scale.connect("value-changed", self._on_opacity_change)

        settings_box.pack_start(self.theme_btn, False, False, 0)
        settings_box.pack_end(opacity_icon, False, False, 0)
        settings_box.pack_end(self.opacity_scale, False, False, 0)

        # ── pack ──
        self.main_box.pack_start(cpu_box, False, False, 3)
        self.main_box.pack_start(ram_box, False, False, 3)
        self.main_box.pack_start(net_box, False, False, 2)
        self.main_box.pack_start(settings_box, False, False, 0)

        self.window.add(self.main_box)

    # ── theme ────────────────────────────────────────────────────────────────

    def _apply_theme(self, theme_name: str):
        self.config["theme"] = theme_name
        effective = _resolve_theme(theme_name)
        css = THEMES.get(effective, THEMES["claro"])
        self.css_provider.load_from_data(css.encode())

        screen = Gdk.Screen.get_default()
        Gtk.StyleContext.add_provider_for_screen(
            screen,
            self.css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 1,
        )
        self._save_config()

    def _on_system_theme_change(self, _settings, _pspec):
        if self.config["theme"] in ("auto", "material-you"):
            self._apply_theme(self.config["theme"])

    def _show_theme_menu(self, button):
        popover = Gtk.Popover.new(button)
        popover.set_position(Gtk.PositionType.BOTTOM)

        vbox = Gtk.Box.new(Gtk.Orientation.VERTICAL, 3)
        vbox.set_margin_top(6)
        vbox.set_margin_bottom(6)
        vbox.set_margin_start(8)
        vbox.set_margin_end(8)

        items = [
            ("claro", "\u2600 Claro"),
            ("oscuro", "\U0001f319 Oscuro"),
            ("auto", "\u2699 Auto"),
            ("liquid-glass", "\u2728 Liquid Glass"),
            ("material-you", "\U0001f3a8 Material You"),
        ]

        group = None
        current = self.config.get("theme", "auto")
        for key, label in items:
            rb = Gtk.RadioButton.new_with_label_from_widget(group, label)
            group = rb
            rb.set_active(key == current)
            rb.connect("toggled", self._on_theme_selected, key, popover)
            vbox.pack_start(rb, False, False, 2)

        popover.add(vbox)
        popover.show_all()
        popover.popup()

    def _on_theme_selected(self, btn, key, popover):
        if btn.get_active():
            popover.popdown()
            self._apply_theme(key)

    # ── opacity ──────────────────────────────────────────────────────────────

    def _on_opacity_change(self, scale):
        val = scale.get_value()
        self.window.set_opacity(val)
        self.config["opacity"] = val
        self._save_config()

    # ── stats tick ───────────────────────────────────────────────────────────

    def _tick_stats(self) -> bool:
        cpu = psutil.cpu_percent(interval=0)
        self.cpu_progress.set_fraction(cpu / 100.0)
        self.cpu_val.set_text(f"{cpu:.0f}%")

        ram = psutil.virtual_memory()
        self.ram_progress.set_fraction(ram.percent / 100.0)
        self.ram_val.set_text(f"{ram.percent:.0f}%")

        self.net_stats.refresh()
        self.down_label.set_text(f"\u25bc {_format_speed(self.net_stats.down)}")
        self.up_label.set_text(f"\u25b2 {_format_speed(self.net_stats.up)}")

        self._tick_counter += 1
        if self._tick_counter % 5 == 0:
            x, y = self.window.get_position()
            if x != self.config.get("x") or y != self.config.get("y"):
                self.config["x"] = x
                self.config["y"] = y
                self._save_config()

        return True

    # ── fullscreen guard ────────────────────────────────────────────────────

    def _tick_fullscreen(self) -> bool:
        on_wayland = bool(os.environ.get("WAYLAND_DISPLAY"))
        fullscreen = not on_wayland and _check_fullscreen_x11()
        self.window.set_keep_above(not fullscreen)
        return True

    # ── window events ────────────────────────────────────────────────────────

    @staticmethod
    def _on_draw(_widget, cr):
        cr.set_source_rgba(0, 0, 0, 0)
        cr.set_operator(1)
        cr.paint()
        return False

    def _on_button_press(self, _widget, event):
        if event.button == 1:
            self.window.begin_move_drag(
                int(event.button),
                int(event.x_root),
                int(event.y_root),
                event.time,
            )
            self._save_pos_pending = True
        return False

    def _on_button_release(self, _widget, _event):
        if self._save_pos_pending:
            self._save_pos_pending = False
            x, y = self.window.get_position()
            self.config["x"] = x
            self.config["y"] = y
            self._save_config()
        return False

    def _on_motion(self, _widget, event):
        return False

    # ── config persistence ───────────────────────────────────────────────────

    def _load_config(self) -> dict:
        try:
            os.makedirs(CONFIG_DIR, exist_ok=True)
            with open(CONFIG_FILE) as f:
                cfg = json.load(f)
            for k in DEFAULT_CONFIG:
                cfg.setdefault(k, DEFAULT_CONFIG[k])
            return cfg
        except (FileNotFoundError, json.JSONDecodeError):
            return dict(DEFAULT_CONFIG)

    def _save_config(self):
        try:
            os.makedirs(CONFIG_DIR, exist_ok=True)
            with open(CONFIG_FILE, "w") as f:
                json.dump(self.config, f, indent=2)
        except OSError:
            pass


# ─── Entry point ─────────────────────────────────────────────────────────────

def main():
    os.makedirs(CONFIG_DIR, exist_ok=True)

    # Single-instance lock
    lock_path = os.path.join(CONFIG_DIR, "lock")
    try:
        fd = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o644)
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except (OSError, BlockingIOError):
        print("El Monitor de Recursos ya está en ejecución.")
        sys.exit(0)

    signal.signal(signal.SIGINT, signal.SIG_DFL)

    ResourceMonitorApp()
    Gtk.main()


if __name__ == "__main__":
    main()
