#!/usr/bin/env python3
"""
Samsung Smart Remote  -  einfache GUI-Fernbedienung für den TV im LAN
=====================================================================
Projekt 2 der Reihe "Samsung Smart TV".

Was diese App macht
-------------------
* Eine kleine GUI mit wenigen Knöpfen (Tkinter, keine Extra-Dependenz).
* Alle Knöpfe + Sektionen stehen in `ButtonConfig.xml` und sind dort
  beliebig erweiterbar/umgestaltbar (Sektionen = wie <div> in HTML).
* "TV verbinden" baut den WebSocket-Fernbedienungskanal auf (wss :8002)
  und zeigt eine Status-LED (grün = verbunden, rot = getrennt,
  orange = verbindet / wartet auf Bestätigung am TV).
* Die anderen Knöpfe senden Tasten (KEY_POWER, KEY_VOLUP, KEY_VOLDOWN,
  KEY_MUTE, KEY_CHUP, KEY_CHDOWN ...) über die offene Verbindung.

WICHTIG - Berechtigung am Fernseher
-----------------------------------
Bei der ersten Verbindung (oder nach `--no-token` / leerer token.txt) fragt
der TV am Gerät "Gerät erlauben?" ab. Du musst das mit der TV-Fernbedienung
bestätigen - das kann dauern. Die App wartet dann (LED orange) bis zu
`listen` Sekunden und speichert den Token in `token.txt`. Beim nächsten
Start wird der Token wiederverwendet -> kein Pop-up mehr.

Start
-----
    ./start.sh          (nutzt den System-Python /usr/bin/python3)
oder direkt:
    /usr/bin/python3 main.py
"""

# Module:
#   main.py    Einstieg (diese Datei)
#   gui.py     GUI-Aufbau: LED, Menü-Button, App, Sektionen; alle Knöpfe
#              originale tk.Button (Farb-Emojis nativ, Schatten/Centering-Defaults)
#   config.py  ButtonConfig.xml / MenuConfig.xml / Unicode-Escapes +
#              automatische tk.Button-Parameter-Deserialisierung (button_kwargs)
#   tvlink.py  WebSocket-Verbindung zum TV (:8002) + App-Start (:8001)
#   theme.py   Farb-Palette der GUI

from __future__ import annotations

import tkinter as tk

from gui import App


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
