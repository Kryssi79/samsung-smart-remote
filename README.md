# Samsung Smart Remote

TV-Fernbedienung mit grafischer Benutzeroberfläche für Samsung Smart-TVs — Verbindung direkt über
das lokale Netzwerk, ohne SmartThings-Cloud. Ein Samsung Smart TV (Tizen) im **selben LAN** wie der
Rechner ist Voraussetzung, z. B. eine Samsung 2020er-TU-Serie.

Getestet wurde es mit einem Samsung Smart TV 6 Series, Modell `GU55TU6979UXZG` (Baujahr 2020).

## Kompatibilität

Theoretisch funktioniert das Tool auf jedem Samsung Smart TV (Tizen), der im selben LAN die
LAN-Remote-Schnittstellen bereitstellt: WebSocket-Remote auf Port 8002 und REST-API auf Port 8001.
Das trifft auf die Samsung-Tizen-Serien ab den 2016er-Modellen zu (z. B. TU- und neuere Reihen,
dazu QLED-/NLED-Modelle). Die konkrete Testbasis ist der Samsung 6 Series 55
(`GU55TU6979UXZG`, Baujahr 2020) — andere Modelle sind nicht getestet. Geräte vor der Tizen-Ära
und Nicht-Samsung-Fernseher werden nicht unterstützt.

## Features

- Direct LAN connection to the TV: WebSocket remote channel (port 8002) plus REST API (port 8001)
- One-time approval popup on the TV; the returned token is stored locally (`token.txt`) and reused for later connects
- Sends key events: power, source, volume, mute, channel and full navigation (arrows, OK, back, exit)
- Starts TV apps by Samsung app ID: Netflix, YouTube, Prime Video, Apple TV, Disney+, Internet
- Status LED on the connect button shows the connection state
- Layout fully configurable: sections, buttons, buttons-per-row, colors and fonts (`GUI/ButtonConfig*.xml`) plus menu items (`GUI/MenuConfig*.xml`)
- Config files included in German, English and Polish

## Screenshots

German UI (`ButtonConfig_DE.xml`):

![Samsung Smart Remote GUI - German](<picture/GUI Bildschirmfoto vom 2026 1.png>)

English UI (`ButtonConfig_EN.xml`):

![Samsung Smart Remote GUI - English](<picture/GUI Screenshot 2026 EN.png>)

## Requirements

- **Python** `Python 3`
- **Tkinter** (for the GUI) `sudo apt install python3-tk`
- **websocket** `sudo apt install python3-websocket`

## Getting started

- Adjust `GUI/ButtonConfig*.xml` if needed (TV IP, app name, buttons, window width).
- Run with `./start.sh`.
- On the first connect the TV shows an approval popup — confirm it once; the token is then saved and reused.

Note: `start.sh` uses the system Python because Tk 8.6 renders color emoji natively in button text.

## Documentation

- `doc/lese_mich.md` — full documentation (German)
- `doc/Key_codes.md` — Samsung TV key-code reference table
- `doc/TV_Apps_Liste.md` — verified Samsung TV app IDs

## Notes

- `token.txt` is a local secret and is excluded from version control via `.gitignore`.