# Samsung Smart Remote

A Tkinter remote-control GUI for Samsung Smart TVs (Tizen) over the local network — no SmartThings cloud required.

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
- **websocket** `sudo apt install python3-websocket`

## Getting started

- Tkinter is included in the standard Python on most Linux systems. `start.sh` uses the system Python because Tk 8.6 renders color emoji natively in button text.
- Adjust `GUI/ButtonConfig*.xml` if needed (TV IP, app name, buttons, window width).
- On the first connect the TV shows an approval popup — confirm it once; the token is then saved and reused.
- Run with `./start.sh`.

## Documentation

- `doc/lese_mich.md` — full documentation (German)
- `doc/Key_codes.md` — Samsung TV key-code reference table
- `doc/TV_Apps_Liste.md` — verified Samsung TV app IDs

## Notes

- `token.txt` is a local secret and is excluded from version control via `.gitignore`.