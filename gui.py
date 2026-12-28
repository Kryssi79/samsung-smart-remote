#!/usr/bin/env python3
"""GUI-Aufbau der Samsung Smart Remote GUI (Tkinter).

LED, Menü-Button, Haupt-App (Sektionen aus ButtonConfig.xml, Menu-Panel,
Status-LED, Verbindungs-/Key-/TvApp-Handler). Alle Knöpfe sind originale
tk.Button: unter System-Python (Tk 8.6) rendern sie Farb-Emojis im Text
nativ, Schatten (relief/bd) und Zentrierung (anchor) sind tk.Button-Defaults.
Jeder zusätzliche tk.Button-Parameter aus ButtonConfig.xml (bg, fg, font,
padx, ...) wird von config.button_kwargs() automatisch geparst und angewendet.
Die Konfiguration kommt aus config.py, die Verbindung aus tvlink.py."""
from __future__ import annotations

import threading
import time
import tkinter as tk

from theme import (BG, BTN_BG, BTN_FG, LED_CONNECTED, LED_DISCONNECTED,
                   LED_WAIT, LED_WAIT_DIM)
from config import (CONFIG_FILE, MENU_CONFIG_FILE, DEFAULT_IP, DEFAULT_APP,
                    DEFAULT_PAUSE, DEFAULT_LISTEN, load_config, load_menu)
from tvlink import TVLink

class LED(tk.Canvas):
    """Kleine runde Status-LED."""

    def __init__(self, parent, size=24, color=LED_DISCONNECTED):
        super().__init__(parent, width=size, height=size,
                         bg=BG, highlightthickness=0, bd=0)
        self._id = self.create_oval(3, 3, size - 3, size - 3,
                                    fill=color, outline="#101010")

    def set(self, color):
        self.itemconfig(self._id, fill=color)


# --------------------------------------------------------------------- Menü-Button
class MenuButton(tk.Canvas):
    """Hamburger-Menü-Button: drei Striche, ganz oben rechts.

    Per Canvas gezeichnet (zuverlässig, unabhängig von der Schrift).
    Klick öffnet das Dropdown-Menü (show_menu).
    """

    def __init__(self, parent, command, size=44, bg=BG,
                 color="#d0d0d0", hover_bg=BTN_BG):
        super().__init__(parent, width=size, height=size, bg=bg,
                         highlightthickness=0, bd=0)
        self._command = command
        self._size = size
        self._bg = bg
        self._hover_bg = hover_bg
        self._color = color
        self._draw(bg, color)
        self.bind("<Enter>", lambda e: self._draw(self._hover_bg, "#ffffff"))
        self.bind("<Leave>", lambda e: self._draw(self._bg, self._color))
        self.bind("<Button-1>", lambda e: self._command())

    def _draw(self, bg, color):
        self.configure(bg=bg)
        self.delete("all")
        s = self._size
        dash_h, gap = 3, 5
        total = 3 * dash_h + 2 * gap
        start = (s - total) // 2
        for i in range(3):
            y = start + i * (dash_h + gap)
            self.create_rectangle(8, y, s - 8, y + dash_h, fill=color, outline="")


# --------------------------------------------------------------------- App


def _parse_win_width(settings):
    """WinWidth aus <settings> als Pixel-Int; 0 = Fenster passt sich automatisch an."""
    try:
        return int(float(settings.get("WinWidth", "0") or 0))
    except (ValueError, TypeError):
        return 0


class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.settings, self.sections = load_config(CONFIG_FILE)
        self.ip = self.settings.get("tv_ip", DEFAULT_IP)
        self.app = self.settings.get("app", DEFAULT_APP)
        self.key_pause = float(self.settings.get("key_pause", DEFAULT_PAUSE))
        self.listen = float(self.settings.get("listen", DEFAULT_LISTEN))
        self.win_width = _parse_win_width(self.settings)
        self.link = TVLink(self.ip, self.app, self.key_pause, self.listen)

        self._blink_job = None
        self._blink_on = False

        self.status_var = tk.StringVar(value="Nicht verbunden")
        self.connect_btn = None
        self._connect_label = "TV verbinden"
        self.led = None
        self.menu = None
        self.menu_btn = None

        self._build_ui()
        self._build_menu()

    # -- UI aufbauen ---------------------------------------------------------
    def _build_ui(self):
        self.root.title("Samsung Smart Remote")
        self.root.configure(bg=BG)

        # Kopfzeile: Titel links, Hamburger-Menü ganz rechts oben
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=12, pady=(10, 2))

        left = tk.Frame(header, bg=BG)
        left.pack(side="left")
        tk.Label(left, text="Samsung Smart Remote", bg=BG, fg="#ffffff",
                 font=("TkDefaultFont", 15, "bold")).pack(anchor="w")
        tk.Label(left, text=f"Ziel: {self.ip}  (LAN / WebSocket)", bg=BG,
                 fg="#9a9a9a", font=("TkDefaultFont", 9)).pack(anchor="w")

        # Hamburger-Menü-Button (3 Striche), ganz oben rechts
        self.menu_btn = MenuButton(header, command=self.show_menu)
        self.menu_btn.pack(side="right", padx=(0, 4))

        # Inhalt: Sektionen (bei "GUI neu laden" neu aufgebaut)
        self.content_frame = tk.Frame(self.root, bg=BG)
        self.content_frame.pack(fill="x", padx=12, pady=6)
        self._build_sections()

        # Statusleiste (unten)
        bar = tk.Label(self.root, textvariable=self.status_var,
                       bg="#16162a", fg="#d0d0d0",
                       font=("TkDefaultFont", 10), anchor="w",
                       padx=10, pady=6)
        bar.pack(fill="x", side="bottom")
        self._apply_width()

    def _apply_width(self):
        """Setzt die Fensterbreite aus WinWidth (Pixel, ButtonConfig.xml)."""
        if self.win_width > 0:
            self.root.update_idletasks()
            h = self.root.winfo_reqheight()
            self.root.geometry(f"{self.win_width}x{h}")

    def _build_sections(self):
        """Baut alle Sektionen aus self.sections in den content_frame."""
        for sec in self.sections:
            frame = tk.LabelFrame(self.content_frame, text=sec["label"] or " ",
                                  bg=BG, fg="#ffffff",
                                  font=("TkDefaultFont", 10),
                                  padx=10, pady=8)
            frame.pack(fill="x", pady=6)
            self._build_section(frame, sec)

    def _build_section(self, frame, sec):
        buttons = sec["buttons"]
        cols = sec.get("btn_per_row") or sec["columns"] or len(buttons) or 1
        width = sec["width"] or 12
        for i, btn in enumerate(buttons):
            r, c = divmod(i, cols)
            action = btn.get("action", "key")
            color = btn.get("color", BTN_BG)
            label = btn.get("label", btn.get("key", "?"))

            if action == "connect":
                # Eine Zelle = Frame mit LED + Knopf (kein Überlappung!)
                self._connect_label = label
                cell = tk.Frame(frame, bg=BG)
                cell.grid(row=r, column=c, sticky="ew", padx=4, pady=2)
                self.led = LED(cell, size=24, color=LED_DISCONNECTED)
                self.led.pack(side="left", padx=(0, 8))
                self.connect_btn = self._make_button(cell, btn, width,
                                                     command=self.on_connect,
                                                     sec_font=sec.get("font"))
                self.connect_btn.pack(side="left", fill="x", expand=True)
            else:
                cmd = self._button_command(btn)
                b = self._make_button(frame, btn, width, command=cmd,
                                      sec_font=sec.get("font"))
                b.grid(row=r, column=c, sticky="nsew", padx=4, pady=2)

        # Spalten Gewichte, damit Knöpfe sich sauber strecken
        for c in range(cols):
            frame.grid_columnconfigure(c, weight=1)

    def _make_button(self, parent, btn, width, command=None, sec_font=None):
        """Originaler tk.Button für alle Knöpfe: Schatten (relief='raised',
        bd=1) und zentrierte Mehrzeilen-Text (anchor='center') sind tk.Button-
        Defaults; mehrere Farb-Emojis und '\r\n'-Zeilen im label rendert Tk
        unter System-Python nativ im Button-Text. Alle zusätzlichen
        Parameter aus der XML (btn['params']: bg, fg, font, padx, ...) werden
        angewendet; Defaults: bg aus 'color'/BTN_BG, fg BTN_FG, Font aus der
        Sektion (sec_font) bzw. TkDefaultFont 11, Breite aus der Sektion."""
        params = dict(btn.get("params", {}))
        params.setdefault("bg", btn.get("color", BTN_BG))
        params.setdefault("fg", BTN_FG)
        if sec_font:
            params.setdefault("font", sec_font)
        params.setdefault("font", ("TkDefaultFont", 11))
        params.setdefault("width", width or 12)
        return tk.Button(parent,
                         text=btn.get("label", btn.get("key", "?")),
                         command=command, **params)

    # -- Status-LED + Text (läuft im Main-Thread) ---------------------------
    def set_status(self, status, message=""):
        if status == "waiting":
            self._start_blink()
        else:
            self._stop_blink()

        color_map = {
            "connected": LED_CONNECTED,
            "disconnected": LED_DISCONNECTED,
            "connecting": LED_WAIT,
            "error": LED_DISCONNECTED,
        }
        c = color_map.get(status)
        if c and self.led:
            self.led.set(c)

        self.status_var.set(message or {
            "connected": "Verbunden - bereit.",
            "disconnected": "Nicht verbunden.",
            "connecting": "Verbinde ...",
            "error": "Fehler - s. Meldung.",
        }.get(status, ""))

    # -- Blinken während des Wartens auf die TV-Bestätigung ------------------
    def _start_blink(self):
        self._blink_on = True
        self._blink()

    def _blink(self):
        if not self.led:
            return
        self.led.set(LED_WAIT if self._blink_on else LED_WAIT_DIM)
        self._blink_on = not self._blink_on
        self._blink_job = self.root.after(700, self._blink)

    def _stop_blink(self):
        if self._blink_job is not None:
            self.root.after_cancel(self._blink_job)
            self._blink_job = None

    # -- vom Worker-Thread: Status an die GUI melden (main-Thread-sicher) ----
    def _post_status(self, status, message):
        self.root.after(0, self.set_status, status, message)

    # -- Verbindungs-Knopf ---------------------------------------------------
    def on_connect(self):
        if self.link.status == "connected":
            self.link.disconnect()
            self.set_status("disconnected", "Getrennt.")
            if self.connect_btn:
                self.connect_btn.config(text=self._connect_label)
            return

        # Verbindung im Worker-Thread aufbauen (GUI bleibt reagierbar)
        self.set_status("connecting", "Verbinde ...")
        if self.connect_btn:
            self.connect_btn.config(state=tk.DISABLED, text="Verbinde ...")

        def worker():
            try:
                self.link.connect(self._post_status)
            finally:
                self.root.after(0, self._finalize_connect_button)

        threading.Thread(target=worker, daemon=True).start()

    def _finalize_connect_button(self):
        if not self.connect_btn:
            return
        if self.link.status == "connected":
            self.connect_btn.config(text="Trennen", state=tk.NORMAL)
        else:
            self.connect_btn.config(text=self._connect_label, state=tk.NORMAL)

    # -- Tasten-Knopf --------------------------------------------------------
    def on_key(self, key):
        if not key:
            return
        if self.link.status != "connected":
            self.status_var.set("Nicht verbunden - bitte zuerst 'TV verbinden'.")
            return
        ok = self.link.send_key(key)
        if ok:
            self.status_var.set(f"Taste gesendet: {key}")
        else:
            self.status_var.set("Senden fehlgeschlagen - Verbindung evtl. verloren.")

    # -- Aktions-Dispatch pro Button -----------------------------------------
    def _button_command(self, btn):
        action = btn.get("action", "key")
        if action == "key":
            return lambda k=btn.get("key", ""): self.on_key(k)
        if action == "TvApp":
            return lambda b=btn: self.on_tvapp(b)
        return lambda a=action: self.status_var.set(f"Unbekannte Button-Aktion: {a}")

    # -- TV-App-Start (action="TvApp" AppID="...") ---------------------------
    def on_tvapp(self, btn):
        """Startet eine App auf dem TV per REST (:8001) - ohne WebSocket."""
        appid = btn.get("AppID") or btn.get("appid") or btn.get("AppId")
        name = btn.get("Name") or btn.get("name") or appid
        if not appid:
            self.status_var.set("TvApp-Knopf ohne AppID - s. ButtonConfig.xml.")
            return
        self.status_var.set(f"Starte {name} (ID {appid}) ...")

        def worker():
            ok, info = self.link.launch_app(appid)
            if ok:
                self._post_status("info", f"App {name} gestartet (ID {appid}).")
            else:
                self._post_status("info", f"App-Start fehlgeschlagen: {info}")

        threading.Thread(target=worker, daemon=True).start()


    # -- Menü (Hamburger oben rechts) ----------------------------------------
    def _build_menu(self):
        """Baut das Dropdown-Menü aus MenuConfig.xml."""
        self.menu = tk.Menu(self.root, tearoff=0,
                            bg="#2b2b40", fg="#ffffff",
                            activebackground=BTN_BG, activeforeground="#ffffff")
        try:
            items = load_menu(MENU_CONFIG_FILE)
        except Exception as e:
            self.status_var.set(f"MenuConfig.xml Fehler: {e}")
            items = [{"label": "Mit TV verbinden", "action": "connect"},
                     {"label": "GUI neu laden", "action": "reload"},
                     {"separator": True},
                     {"label": "Beenden", "action": "exit"}]
        for it in items:
            if it.get("separator") or not it.get("action"):
                self.menu.add_separator()
                continue
            action = it["action"]
            label = it.get("label") or action
            if action == "connect":
                self.menu.add_command(label=label, command=self.on_connect)
            elif action == "reload":
                self.menu.add_command(label=label, command=self.reload_config)
            elif action == "exit":
                self.menu.add_command(label=label, command=self.on_exit)
            else:
                self.menu.add_command(label=label,
                                      command=self._unknown_menu_action(action))

    def _unknown_menu_action(self, action):
        def fn():
            self.status_var.set(f"Unbekannte Menü-Aktion: {action}")
        return fn

    def show_menu(self):
        """Öffnet das Menü unter dem Hamburger-Button (oben rechts)."""
        x = self.menu_btn.winfo_rootx()
        y = self.menu_btn.winfo_rooty() + self.menu_btn.winfo_height()
        self.menu.tk_popup(x, y)

    # -- Menü-Aktionen -------------------------------------------------------
    def reload_config(self):
        """Lädt ButtonConfig.xml + MenuConfig.xml neu - ohne Neustart."""
        try:
            settings, sections = load_config(CONFIG_FILE)
        except Exception as e:
            self.status_var.set(f"ButtonConfig.xml Fehler: {e}")
            return
        self.settings = settings
        self.sections = sections
        self.ip = settings.get("tv_ip", DEFAULT_IP)
        self.app = settings.get("app", DEFAULT_APP)
        self.key_pause = float(settings.get("key_pause", DEFAULT_PAUSE))
        self.listen = float(settings.get("listen", DEFAULT_LISTEN))
        self.win_width = _parse_win_width(settings)
        self.link.ip = self.ip
        self.link.app = self.app
        self.link.key_pause = self.key_pause
        self.link.listen = self.listen
        self.connect_btn = None
        self.led = None
        self._connect_label = "TV verbinden"
        for w in self.content_frame.winfo_children():
            w.destroy()
        self._build_sections()
        self._apply_width()
        self._finalize_connect_button()
        self._build_menu()
        self.set_status(self.link.status, "GUI neu geladen.")

    def on_exit(self):
        """Beenden: Verbindung schließen und Fenster schließen."""
        try:
            self.link.disconnect()
        except Exception:
            pass
        self.root.destroy()


