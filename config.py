#!/usr/bin/env python3
"""Konfiguration der Samsung Smart Remote GUI.

* load_config / load_menu  -> ButtonConfig.xml / MenuConfig.xml
* decode_unicode_escapes   -> '\u2302' / '\U0001F3E0' in echte Zeichen
* Pfade und Defaults 
"""
from __future__ import annotations

import os
import re
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(HERE, "GUI/ButtonConfig_EN.xml")
MENU_CONFIG_FILE = os.path.join(HERE, "GUI/MenuConfig_EN.xml")
TOKEN_FILE = os.path.join(HERE, "token.txt")

DEFAULT_IP = "192.168.178.40"
DEFAULT_APP = "TVRemoteCtrl"
PORT_WS = 8002
PORT_REST = 8001            # HTTP-Endpunkt für App-Start (TvApp)
DEFAULT_PAUSE = 0.25          # s zwischen Tasten (>= 200-300 ms)
DEFAULT_LISTEN = 60.0         # s auf die Erlaubnis-Antwort des TVs warten


# --------------------------------------------------------------------- Config
def load_config(path: str):
    """Liest ButtonConfig.xml. Gibt (settings, sections) zurück.

    settings: dict mit tv_ip, app, key_pause, listen
    sections: Liste von {"label":..,"columns":..,"width":..,"buttons":[..]}
              jeder button: {"label":..,"action":..,"key":..,"color":..,"led":..}
    """
    tree = ET.parse(path)
    root = tree.getroot()

    settings_el = root.find("settings")
    settings = dict(settings_el.attrib) if settings_el is not None else {}

    sections = []
    for sec in root.findall("section"):
        buttons = [dict(btn.attrib) for btn in sec.findall("button")]
        for b in buttons:
            if "label" in b:
                b["label"] = decode_unicode_escapes(b["label"])
            b["params"] = button_kwargs(b)
        sections.append({
            "label": decode_unicode_escapes(sec.get("label", "")),
            "columns": int(sec.get("columns", "0") or 0),
            "btn_per_row": int(sec.get("Btn_per_row") or sec.get("btn_per_row") or 0),
            "width": int(sec.get("width", "0") or 0),
            "font": parse_font(sec.get("font", "")) or None,  # Default-Font der Sektion
            "buttons": buttons,
        })
    return settings, sections


def load_menu(path: str):
    """Liest MenuConfig.xml. Gibt eine Liste von Menü-Einträgen zurück.

    Jeder Eintrag: {"label":.., "action":..}  (klickbarer Menü-Punkt)
    oder {"separator": True} (Trennstrich, ohne Action).
    Ein <item> ohne action wird ebenfalls als Trennstrich gewertet.
    """
    tree = ET.parse(path)
    root = tree.getroot()
    items = []
    for child in root:
        if child.tag == "separator":
            items.append({"separator": True})
        elif child.tag == "item":
            action = child.get("action")
            label = child.get("label") or (action or "?")
            items.append({"label": label, "action": action or None})
        # Unbekannte Tags werden ignoriert.
    return items


_UNICODE_ESCAPE = re.compile(r"\\u([0-9a-fA-F]{4})|\\U([0-9a-fA-F]{8})")


def decode_unicode_escapes(text: str):
    """Löst Unicode-Escapes in Labels auf: '\\u2302' -> '⌂', '\\U0001F3E0' -> '🏠'.
    Damit lassen sich Symbole aus Unicode-Tabellen (z. B. key-shortcut.com)
    als reiner Code eintragen, statt das Zeichen zu kopieren. Ungültige
    Sequenzen bleiben als Text stehen (kein Crash).

    Zusätzlich: Zeilen-Enden. Im XML stehen '\\r\\n' / '\\n' als
    Backslash-Sequenzen (XML normalisiert echte Zeilen im Attribut zu
    Spaces); sie werden hier zu echten '\\n' (Zeilenwechsel im Button).
    Auch echte CR/LF werden auf '\\n' normalisiert."""
    def repl(m):
        return chr(int(m.group(1) or m.group(2), 16))
    s = _UNICODE_ESCAPE.sub(repl, text)
    s = s.replace("\\r\\n", "\n").replace("\\n", "\n").replace("\\r", "\n")
    return s.replace("\r\n", "\n").replace("\r", "\n")


# ------------------------------------------- tk.Button-Parameter aus der XML
# Jedes Attribut eines <button> das KEIN Logik-Key ist, wird als tk.Button-
# Parameter geparst und automatisch an den Button übergeben (button_kwargs).
# So funktioniert jeder tk.Button-Parameter optional aus der XML:
#   bg, fg, activebackground, activeforeground, relief, anchor, justify,
#   cursor, bd, width, height, padx, pady, wraplength  und font="Blobmoji, 16"
# Unbekannte Parameter werden ignoriert (kein Crash). 'color' ist ein
# Legacy-Alias für 'bg'.
_LOGIC_KEYS = {"id", "label", "action", "key", "AppID", "appid", "AppId",
               "Name", "name", "led"}
_INT_PARAMS = {"bd", "width", "height", "padx", "pady", "wraplength"}
_STR_PARAMS = {"bg", "fg", "activebackground", "activeforeground",
               "relief", "anchor", "justify", "cursor", "state"}
_ALIAS = {"color": "bg"}


def parse_font(value: str):
    """"Blobmoji, 16" / "Sans, 12 bold" -> Font-Tuple ('Sans', 12, 'bold').
    Trennung nur per Komma (Familien mit Spaces erlaubt); nach dem Komma:
    Zahl = Größe, Text = Stil."""
    parts = [p.strip() for p in value.split(",") if p.strip()]
    if not parts:
        return None
    fam = parts[0]
    nums, styles = [], []
    for p in parts[1:]:
        for tok in p.split():
            try:
                nums.append(int(tok))
            except ValueError:
                styles.append(tok)
    return (fam, *nums, *styles)


def button_kwargs(btn: dict) -> dict:
    """Deserialisiert alle tk.Button-Parameter aus dem XML-Attribut-Dict:
    Logik-Keys raus, Alias color->bg, ints parsen, font als Tuple.
    Unbekannte Parameter werden ignoriert."""
    out = {}
    for k, v in btn.items():
        if k in _LOGIC_KEYS:
            continue
        name = _ALIAS.get(k, k)
        if name in _INT_PARAMS:
            try:
                out[name] = int(v)
            except ValueError:
                continue
        elif name == "font":
            f = parse_font(v)
            if f:
                out["font"] = f
        elif name in _STR_PARAMS:
            out[name] = v
    return out
