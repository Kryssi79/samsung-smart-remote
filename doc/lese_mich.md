# Samsung Smart Remote – eine kleine TV-Fernbedienung-GUI 

Das ist eine **einfache GUI mit wenigen Knöpfen**, die einen **Samsung Smart TV direkt im lokalen Netzwerk** steuert – ohne Cloud, ohne OAuth. Alle Knöpfe und Sektionen stehen in `ButtonConfig.xml` und sind dort **beliebig erweiterbar und umgestaltbar**. Das Menü (Hamburger ☰ oben rechts) kommt aus der eigenen `MenuConfig.xml`.

---

## Was die App macht 

1. **Config laden** – `ButtonConfig.xml` wird gelesen: Sektionen (als Rahmen mit Überschrift, wie ein `<div>` in HTML) und ihre Knöpfe.
2. **GUI bauen** – aus der Config entstehen die Knöpfe; der „TV verbinden"-Knopf bekommt eine **Status-LED**.
3. **Verbinden** – der Knopf baut den WebSocket-Fernbedienungskanal auf (`wss://<TV_IP>:8002/...`, TLS, selbstsigniert). Die LED zeigt den Status.
4. **Berechtigung/Token** – beim ersten Mal fragt der TV am Gerät „Gerät erlauben?" ab (Pop-up). Die **LED blinkt orange**, bis du am TV bestätigst; danach kommt ein **Token**, der in `token.txt` gespeichert wird. Beim nächsten Start wird er wiederverwendet → **kein Pop-up**.
5. **Tasten senden** – die anderen Knöpfe senden ihre Taste (z. B. Lauter/Leiser, Kanal, Power) über die offene Verbindung.

Der „TV verbinden"-Knopf ist ein **Toggle**.

---

## Voraussetzungen

- **Python** `Python 3 ` 
- **websocket** `sudo apt install python3-websocket ` 

---

## Schnellstart

```bash
./start.sh
```

Beim **ersten** „TV verbinden"-Klick erscheint am TV das Pop-up **„Gerät erlauben?"** – bitte mit der TV-Fernbedienung bestätigen.

---

## Modul-Struktur

Der Code ist bewusst **nicht in einer Datei** gekoppelt, sondern in Module geteilt:

| Datei | Aufgabe |
|---|---|
| `main.py` | Einstieg: `tk.Tk()` + `App(root)` |
| `gui.py` | GUI-Aufbau: Status-LED, Hamburger-Menü, Haupt-App, Sektionen, Handler; alle Knöpfe originale `tk.Button` |
| `config.py` | `ButtonConfig.xml` / `MenuConfig.xml` laden, Unicode-Escape-Auflösung, **automatische Deserialisierung der tk.Button-Parameter** (`button_kwargs`), Pfade/Defaults |
| `tvlink.py` | WebSocket-Verbindung zum TV (:8002), Token, App-Start per REST (:8001) |
| `theme.py` | Farb-Palette der GUI (LED-, Flächen-, Knopf-Farben) |

Die Icon-Strings in `ButtonConfig.xml` stehen dabei **in derselben Form wie das
`utf_Test.py`-Beispiel**: rohe Emojis mit Variations-Selector, z. B. `"🏠"`,
`"▶️"` (U+25B6 U+FE0F), `"⚙️"` — die GUI läuft mit dem System-Python (Tk 8.6),
wo Tk Farb-Emojis im `tk.Button`-Text **nativ farbig** rendert: beliebig viele
Emojis pro Knopf, `\r\n` trennt Zeilen, Schatten und Zentrierung sind
tk.Button-Defaults (`relief='raised'`, `bd=1`, `anchor='center'`).

---

## Die Oberfläche & die Status-LED

| LED-Farbe | Bedeutung |
|---|---|
| 🟢 **grün** | verbunden – Knöpfe funktionieren |
| 🔴 **rot** | nicht verbunden / Fehler |
| 🟠 **orange** | verbindet **oder wartet auf deine Bestätigung am TV** |

Die Knöpfe kommen aus `ButtonConfig.xml`, gegliedert in **Sektionen** (Rahmen mit Überschrift):

| Sektion | Knöpfe | Taste |
|---|---|---|
| **Verbindung** | „TV verbinden" (mit LED) | – (Verbinden/Trennen) |
| **An / Aus** | „Power" | `KEY_POWER` (ein/aus Toggle) |
| **Lautstärke** | „- Lautstärke", „+ Lautstärke", „Stumm" | `KEY_VOLDOWN`, `KEY_VOLUP`, `KEY_MUTE` |
| **Kanal** | „- Kanal", „+ Kanal" | `KEY_CHDOWN`, `KEY_CHUP` |
| **Navigation** | „⌂ HOME" u. a. | `KEY_HOME`, `KEY_UP`, … (Farb-Emojis im Knopf-Text, s. „Icons & UTF-8") |
| **TV Apps** | „Netflix", „YouTube", „Prime Video", „Apple TV", „Disney+", „Internet" | `action="TvApp"` – startet die App per ID auf dem TV (s. unten) |

---

## Das Menü (Hamburger ☰) & `MenuConfig.xml`

Ganz **oben rechts** sitzt der **Hamburger-Menü-Button** (drei Striche ☰ – der Klassiker). Ein Klick öffnet ein Dropdown-Menü, dessen Punkte in der eigenen **`MenuConfig.xml`** stehen – genauso leicht erweiterbar wie die Knöpfe.

### Die Menü-Punkte (aktuell)

| Punkt | Action | Bedeutung |
|---|---|---|
| **Mit TV verbinden** | `connect` | Identische Funktion wie der „TV verbinden"-Knopf aus `ButtonConfig.xml` (Verbinden/Trennen + LED). |
| **GUI neu laden** | `reload` | Lädt `ButtonConfig.xml` **und** `MenuConfig.xml` neu – **ohne** das Programm neu zu starten. Praktisch zum Testen von Layout-/Knopf-Änderungen. |
| *(Trennstrich)* | *(ohne Action)* | Ein `<separator/>` – reine Trennung, nicht klickbar. |
| **Beenden** | `exit` | Trennt die Verbindung und beendet das Tool. |

### Aufbau von `MenuConfig.xml`

```xml
<menu>
  <item id="connect" label="Mit TV verbinden" action="connect"/>
  <item id="reload"  label="GUI neu laden"     action="reload"/>
  <separator/>
  <item id="exit"    label="Beenden"           action="exit"/>
</menu>
```

Die **Reihenfolge** der Einträge = die Reihenfolge im Menü. Ein `<separator/>` (oder ein `<item>` **ohne** `action`) ist ein **Trennstrich**.

### Menü-Punkt hinzufügen

Neuer Punkt = **eine `<item>`-Zeile** ergänzen:

```xml
<item id="mein_punkt" label="Mein Punkt" action="reload"/>
```

> Die drei Actions `connect`, `reload` und `exit` sind fest mit der App verdrahtet. Ein **neuer, unbekannter** `action`-Wert wird zur Laufzeit als „Unbekannte Menü-Aktion" in der Statusleiste angezeigt (crash-free) – du kannst die Config also gefahrlos experimentieren.

---

## Die Berechtigungs-Abfrage am Fernseher (wichtig!)

> **⚠️ Bedenke die Berechtigungs-Abfrage am Fernseher!**

Beim **ersten** „TV verbinden" (oder nach gelöschter `token.txt`) zeigt der TV ein kleines **Pop-up („Gerät erlauben?")** und **wartet auf deine Bestätigung mit der TV-Fernbedienung**:

- Der TV antwortet **erst nach** der Erlaubnis.
- Die **LED blinkt orange**, bis du bestätigst. Die App wartet standardmäßig **60 Sekunden** (`listen` in der Config).
- **Behandle einen langsamen/stillen TV in diesem Fenster nicht als Fehler.**
- Nach der Bestätigung speichert die App den **Token** in `token.txt` (neben der App, **nicht** im Quellcode – er ist ein Secret).

**Im Folge-Lauf** wird der Token wiederverwendet → **kein Pop-up**, der TV antwortet sofort (LED wird grün).

> **Pop-up komplett abschalten (optional, am TV):**
> Einstellungen → Allgemein & Datenschutz → Externe Geräteverwaltung → Geräteverbindungsmanager → Zugriffsbenachrichtigung → **„Immer erlauben"** wählen.

---

## `token.txt`

- Enthält den TV-Berechtigungs-Token (**Secret** – nicht ins Repo/Quellcode einchecken).
- Die Datei ist **vorbefüllt mit Kommentaren** (was vor `#` steht, wird ignoriert). Beim ersten erfolgreichen „TV verbinden" schreibt die App den echten Token hinein.
- Beim nächsten Start wird er **automatisch** gelesen und wiederverwendet.
- Zurücksetzen: `token.txt` leeren (oder Kommentare lassen) → erzwingt die Pop-up-Registrierung beim nächsten „TV verbinden".

---

## `ButtonConfig.xml` – Sektionen & Knöpfe frei anpassen

Jeder `<section>` ist eine **eigene Sektion** (Rahmen + Überschrift, wie ein `<div>` in HTML). Reihenfolge, Umfang und Farben sind frei wählbar.

### Aufbau

```xml
<config>
  <settings tv_ip="192.168.178.40" app="TVRemoteCtrl" key_pause="0.25" listen="60"/>

  <section id="beispiel" label="Meine Sektion" columns="2" width="14">
    <button id="b1" label="Knopf 1" action="key" key="KEY_VOLUP"/>
    <button id="b2" label="Knopf 2" action="key" key="KEY_VOLDOWN" color="#3b3b5c"/>
  </section>
</config>
```

### Was die Attribute bedeuten

| Wo | Attribut | Bedeutung |
|---|---|---|
| `<settings>` | `tv_ip` | Ziel-IP des TVs (Default `192.168.178.40`) |
| `<settings>` | `app` | App-Name fürs Pop-up – **stabil halten** (ein neuer Name löst das Pop-up erneut aus!) |
| `<settings>` | `key_pause` | Pause zwischen Tasten in s (Default `0.25`) |
| `<settings>` | `listen` | Sekunden, die auf die TV-Erlaubnis gewartet werden (Default `60`) |
| `<section>` | `label` | Überschrift des Rahmens |
| `<section>` | `columns` | Knöpfe pro Zeile (`0`/fehlend = alle in eine Zeile) |
| `<section>` | `Btn_per_row` | Knöpfe pro Zeile – **hat Vorrang vor `columns`**, wenn gesetzt (z. B. `Btn_per_row="3"` = 3 pro Zeile) |
| `<section>` | `width` | Knöpfbreite in Zeichen |
| `<button>` | `label` | Knopf-Text |
| `<button>` | `action` | `connect` (Verbinden + LED), `key` (Taste senden) oder `TvApp` (TV-App starten, s. unten) |
| `<button>` | `key` | Taste, die gesendet wird (bei `action="key"`) |
| `<button>` | `AppID` | Samsung-App-ID zum Start (bei `action="TvApp"`) |
| `<button>` | `Name` | optionaler Anzeigename für die Status-Meldung (bei `TvApp`) |
| `<button>` | `color` | Knopf-Farbe `#rrggbb` (optional) |

> **Key-Codes:** maßgebliche Quelle ist Key_codes.md. 
Der TV ignoriert unbekannte Codes **still** (kein Fehler, keine Reaktion).

---

## TV Apps starten (`action="TvApp"`)

Eine Samsung-App auf dem TV lässt sich per **HTTP-POST auf Port 8001** starten — ohne WebSocket und ohne Berechtigungs-Popup:

```
POST http://<TV_IP>:8001/api/v2/applications/<AppID>   -> 200 "true"
```

In der `ButtonConfig.xml`:

```xml
<button id="app_netflix" label="🎬 Netflix" action="TvApp" AppID="3201907018807"/>
```

| Attribut | Bedeutung |
|---|---|
| `action="TvApp"` | startet die App per REST beim Klick (läuft im Worker-Thread, blockiert die GUI nicht) |
| `AppID="…"` | die Samsung-App-ID des TV (Pflicht) |
| `Name="…"` | optionaler Anzeigename in der Statusleiste |

Der Status unten im Fenster meldet das Ergebnis („App … gestartet" bzw. „App-Start fehlgeschlagen: …"). Eine **ungültige/fehlende ID** liefert HTTP 404 — der TV antwortet dann mit einer passenden Meldung in der Statusleiste.

> **App-IDs:** verifizierte IDs stehen in `TV_Apps_Liste.md`.

### tk.Button-Parameter aus der XML 

Jeder tk.Button-Parameter ist pro Knopf **optional** 

| Parameter | Beispiel |
|---|---|
| `bg` / `fg` | `bg="#d0d0ff"` (`color="#rrggbb"` ist ein Legacy-Alias für `bg`) |
| `font` | `font="Blobmoji, 16"` oder `font="Noto Color Emoji, 16"` (Komma-Form; Zahl = Größe, Text = Stil) |
| `padx` / `pady` | `padx="15" pady="7"` |
| `width` / `height` / `bd` / `wraplength` | Ganzzahl |
| `relief` / `anchor` / `justify` / `cursor` | `raised`, `center`, `left`, … |
| `activebackground` / `activeforeground` / `state` | als String |

Unbekannte Attribute werden ignoriert (kein Crash). 

Zusätzlich kann jede `<section>` einen `font`-Attribute tragen:
`<section label="Fernbedienung" font="Blobmoji, 16" ...>` setzt den
Default-Font für **alle Buttons dieser Sektion**. 


### Symbole als UTF8-Code (Unicode-Escape)

Symbole lassen sich auch als **Code** eintragen statt als kopiertes Zeichen — genau wie in
Unicode-Tabellen (z. B. [key-shortcut.com](https://www.key-shortcut.com/schriftsysteme/35-symbole/symbole-typographie)):

```xml
<button id="p" label="\u2302 POWER"  action="Power" key="KEY_POWER"/>
<button id="h" label="\U0001F3E0 HOME" action="Home" key="KEY_HOME"/>
```


Verifiziert renderbar (24.12.2026): ⌂ `U+2302` · ⏻ `U+23FB` · ▶ `U+25B6` · ⚙ `U+2699` ·
✓ `U+2713` · ✳ `U+2733` · ⚠ `U+26A0` · ⚡ `U+26A1`; Astral-Plane-Emojis (z. B. 💩
`U+1F4A9`) rendert Tk 8.6 nativ farbig im Button-Text.

---

## Key-Codes (Kurzfassung)

Maßgebliche Quelle: `Key_codes.md`.

| Zweck | Code |
|---|---|
| Lauter | `KEY_VOLUP` |
| Leiser | `KEY_VOLDOWN` |
| Stumm | `KEY_MUTE` |
| Kanal rauf/runter | `KEY_CHUP`, `KEY_CHDOWN` |
| Letzter Kanal | `KEY_PRECH` |
| Kanal-Liste | `KEY_CH_LIST` |
| Navigation | `KEY_UP`, `KEY_DOWN`, `KEY_LEFT`, `KEY_RIGHT`, `KEY_ENTER`, `KEY_BACK` |
| Ziffern | `KEY_0` … `KEY_9` |

---

## Troubleshooting

| Symptom | Ursache / Lösung |
|---|---|
| `Paket 'websocket-client' fehlt` | Mit dem falschen Interpreter gestartet → GUI mit `/usr/bin/python3 main.py` bzw. `./start.sh` starten (dort sind `websocket` und `requests` vorhanden). |
| LED blinkt orange, nichts passiert | Die App **wartet auf deine Bestätigung am TV** (Pop-up „Gerät erlauben?"). Mit der TV-Fernbedienung bestätigen; ggf. `listen` in der Config erhöhen. |
| Nach dem Verbinden kein Pop-up, aber LED bleibt orange | Ev. ungültiger/leerer Token → `token.txt` zurücksetzen und neu „TV verbinden". |
| Knopf „macht nichts", aber kein Fehler | **Falscher Key-Code** → exakten Code aus `Key_codes.md` nehmen (`KEY_VOLUP` statt `KEY_VOLUMEUP`). |
| „Nicht verbunden – bitte zuerst 'TV verbinden'." | Ein Tasten-Knopf geklickt, bevor verbunden wurde → zuerst „TV verbinden". |
| Emoji im Knopf-Text erscheint als Kästchen oder verschwindet | GUI mit dem Venv-Python (Tk 9.0.4) statt mit dem System-Python (Tk 8.6) gestartet → mit `/usr/bin/python3 main.py` bzw. `./start.sh` starten. |
| „App-Start fehlgeschlagen: HTTP 404" | **App-ID nicht installiert/ungültig** auf diesem TV → ID in `TV_Apps_Liste.md` gegenprüfen (per `GET :8001/api/v2/applications/<ID>`). |
| GUI startet nicht / kein Fenster | Tkinter fehlt (selten) oder kein Display → auf dem Desktop normalerweise via `./start.sh`. |

---

Stand: Dezember 2026. Getestet auf einem Samsung GU55TU6979UXZG (Tizen, 2020er-TU-Serie) im LAN.

