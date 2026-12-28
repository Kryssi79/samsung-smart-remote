# Samsung Smart Remote

A graphical remote control for Samsung Smart TVs — direct connection over the local network, no
SmartThings cloud required. A Samsung Smart TV (Tizen) in the **same LAN** as the computer is the
prerequisite, e.g. a Samsung TU-series model from 2020.

Tested with a Samsung Smart TV 6 Series, model `GU55TU6979UXZG` (model year 2020).

## Compatibility

Theoretically the tool works on any Samsung Smart TV (Tizen) that exposes the LAN remote interfaces
in the same LAN: the WebSocket remote on port 8002 and the REST API on port 8001. That applies to
Samsung's Tizen series from the 2016 models onward (e.g. the TU and newer series, plus QLED/NLED
models). The concrete test basis is the Samsung 6 Series 55 (`GU55TU6979UXZG`, model year 2020);
other models are untested. Devices from before the Tizen era and non-Samsung TVs are not supported.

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