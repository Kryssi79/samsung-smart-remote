# TV_Apps_Liste.md — Installierte Apps auf meinem Samsung TV

## Kurze Info: Für welchen TV ist diese Liste?

Diese Liste wurde per LAN an einem **Samsung Tizen Smart TV** ermittelt:

| | |
|---|---|
| **Modell** | Samsung 6 Series (55") — intern `GU55TU6979UXZG` (2020, „Kantsu" UHD-Basic) |
| **IP** | `192.168.178.40` (selbe WiFi/LAN) |
| **API** | REST `http://192.168.178.40:8001/api/v2/` |

**Wichtig:** Samsung-**App-IDs sind TV- und regionsspezifisch** (Quelle: Home-Assistant-Community,
Thread „Control Samsung TV application"). Die IDs unten sind **für diesen TV** gültig. Auf anderen
TVs oder in anderen Regionen können dieselben Apps **andere IDs** haben.

---

## Wie die Liste entsteht (und ihre Grenze)

Auf dieser Firmware gibt es **keinen vollständigen „alle Apps listen"-Endpunkt**:

- `GET /api/v2/applications/` (Liste ohne ID) → **404**
- `ed.installedApp.get` über WebSocket (`:8002`) 
  Die Verbindung wurde automatisch autorisiert (kein Pop-up nötig, der Token war gültig), aber das
  Event `ed.installedApp.get` brachte **0 Antworten** zurück. Der TV **ignoriert ed.\*-Events** auf
  dieser Firmware — bestätigt den Community-Befund für neuere Tizen-TVs.

Die Liste wurde daher per **Catalog-Probe bekannter App-IDs** ermittelt:

```
GET http://192.168.178.40:8001/api/v2/applications/<id>
```

- **HTTP 200** → App ist installiert (TV liefert Name + Version zurück)
- **HTTP 404** → nicht installiert / ID für diesen TV nicht gültig

> **Grenze:** Das ist eine **Catalog-Probe, keine vollständige Liste.** Installierte Apps, die
> nicht im Catalog standen, fehlen. Eine **vollständige** Liste ist per LAN-REST auf dieser
> Firmware **nicht möglich** (`ed.installedApp.get` ignoriert, kein Listen-Endpunkt).
> Vollständige Liste nur über: **sdb + Developer-Mode** (Apps → My Apps → `12345`, dann
> `sdb app.list`) oder die **SmartThings-Cloud-API** (Cloud, nicht LAN).

---

## Installierte Apps (HTTP 200) — Stand 23.12.2026

| App | ID | `running` | `visible` | `version` |
|-----|----|:---------:|:---------:|-----------|
| **Netflix** | `3201907018807` | ✅ true | ⚠️ false | 5.2.59020 |
| **YouTube** | `111299001912` | false | false | 2.1.498 |
| **Prime Video** | `3201910019365` | false | false | 5.3.1 |
| **Apple TV** | `3201807016597` | false | false | 16.2.0 |
| **Disney+** | `MCmYXNxgcu.DisneyPlus` | false | false | 26.4.0 |
| **Internet** (Browser) | `3201907018784` | ✅ true | ✅ true | 3.5.10100 |

**Hinweis zu `visible`:** Netflix meldete `visible:false`, obwohl es kurz vorher im Vordergrund war
(von dir bestätigt). Das ist ein **Live-Beleg**, dass der `visible`-Flag laggt bzw. auf manchen
Apps unzuverlässig ist (vgl. cleanyourtv #441, @agent-device/tizen, samstream).
**`running` ist der verlässliche Start-Beweis, `visible` nur ein Vordergrund-Hinweis.**

**Besonderheit Disney+:** Die ID ist eine **String-ID** (`MCmYXNxgcu.DisneyPlus`), keine Zahl —
der REST-Endpunkt akzeptiert beide Formen. Die numerische Alternate-ID `3202204027038` gibt auf
diesem TV 404 zurück.

---

## Felder, die die API pro App liefert

`GET /api/v2/applications/<id>` liefert diese Felder:

| Feld | Bedeutung |
|------|-----------|
| `id` | Samsung-App-ID (numerisch **oder** String, wie bei Disney+) |
| `name` | App-Name |
| `running` | App ist gestartet (Prozess lebt) — auch im Hintergrund |
| `visible` | App ist (laut TV) im Vordergrund/sichtbar — kann laggen/unzuverlässig sein |
| `version` | Installierte App-Version |

---

## Geprüft, aber 404 (nicht installiert / ID für diesen TV nicht gültig)

Diese IDs (Kandidaten aus dem HA-Community-Thread + eigene Kandidaten) gaben **404** zurück:

`3201601007625` (Hulu) · `3201701017625` (Spotify) · `3201804016557` (Plex) ·
`3201803016545` (Twitch) · `3202205027138` (TikTok) · `11101200001` (altes Netflix) ·
`3202204027038` (alte Disney+) · + Kandidaten für Samsung TV Plus / Web Browser / Smart Hub.

**404 bedeutet:** entweder nicht installiert, oder die ID ist für diesen TV / diese Region nicht gültig.

---

## Quellen

- Home Assistant Community: [Control Samsung TV application (Netflix, Youtube)](https://community.home-assistant.io/t/control-samsung-tv-application-netflix-youtube/798750) — App-IDs sind TV/regionsspezifisch; REST-Start über `:8001/api/v2/applications/<id>`.
- Samsung Developer: [Debugging SmartView receiver apps](https://developer.samsung.com/smarttv/develop/extension-libraries/smart-view-sdk/receiver-apps/debugging.html) — `:8001/api/v2/`-API; Developer-Mode über Apps → My Apps → `12345`.
- Eigene Messung: 23.12.2026, TV `192.168.178.40` (Catalog-Probe mit Pausen gegen Rate-Limiting).
