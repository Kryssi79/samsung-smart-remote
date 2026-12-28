#!/usr/bin/env python3
"""TV-Verbindung der Samsung Smart Remote GUI (LAN, WebSocket :8002).

Die Verbindung läuft in einem eigenen Thread; die GUI liest die
Event-Queue (Status, Fehler, TV-Antworten) per after()-Poll. Der TV
verlangt eine einmalige Erlaubnis-Bestätigung am Gerät (Pop-up); die
GUI zeigt das als Status-LED und speichert den Token in token.txt.
"""
from __future__ import annotations

import base64
import json
import os
import queue
import ssl
import sys
import threading
import time
import urllib.error
import urllib.request
from urllib.parse import quote

# Third-Party-Import mit freundlicher Fehlermeldung
try:
    import websocket  # pip: websocket-client
except ImportError:
    sys.exit(
        "Paket 'websocket-client' fehlt.\n"
        "Bitte das venv nutzen:  ./start.sh\n"
        "oder:  ../.venv/bin/pip install websocket-client"
    )

from config import (TOKEN_FILE, DEFAULT_IP,
                             DEFAULT_APP, DEFAULT_PAUSE,
                             DEFAULT_LISTEN)

PORT_WS = 8002
PORT_REST = 8001            # HTTP-Endpunkt für App-Start (TvApp)


# --------------------------------------------------------------------- TV-Link
class TVLink:
    """Hält die WebSocket-Verbindung zum TV und sendet Tasten."""

    def __init__(self, ip: str, app: str, key_pause: float, listen: float):
        self.ip = ip
        self.app = app
        self.key_pause = key_pause
        self.listen = listen
        self.ws = None
        self.q = None
        self._lock = threading.Lock()
        self.status = "disconnected"
        self.token = self._load_token()

    # -- Token ---------------------------------------------------------------
    def _load_token(self):
        if os.path.exists(TOKEN_FILE):
            with open(TOKEN_FILE) as f:
                lines = [ln.strip() for ln in f
                         if ln.strip() and not ln.strip().startswith("#")]
            return lines[0] if lines else None
        return None

    def _save_token(self, tok: str):
        with open(TOKEN_FILE, "w") as f:
            f.write(tok + "\n")
        self.token = tok

    # -- URL -----------------------------------------------------------------
    def _url(self):
        name_b64 = base64.b64encode(self.app.encode()).decode()
        url = (f"wss://{self.ip}:{PORT_WS}/api/v2/channels/"
               f"samsung.remote.control?name={quote(name_b64, safe='')}")
        if self.token:
            url += f"&token={self.token}"
        return url

    # -- Reader-Thread -------------------------------------------------------
    def _start_reader(self):
        q = queue.Queue()

        def reader():
            while True:
                try:
                    raw = self.ws.recv()
                    q.put(raw)
                except websocket.WebSocketTimeoutException:
                    continue
                except Exception:
                    q.put(None)      # None = Verbindung beendet
                    break

        threading.Thread(target=reader, daemon=True).start()
        return q

    # -- Monitor-Thread (läuft nach dem Verbindungsaufbau) -------------------
    def _start_monitor(self, report):
        def monitor():
            while self.ws is not None:
                try:
                    raw = self.q.get(timeout=0.5)
                except queue.Empty:
                    continue
                if raw is None:
                    self.status = "disconnected"
                    report("disconnected", "Verbindung zum TV beendet.")
                    break
                try:
                    msg = json.loads(raw)
                except json.JSONDecodeError:
                    continue
                if msg.get("event") == "ms.error":
                    # Fehler melden, aber Verbindung halten (LED bleibt grün)
                    report("info", f"TV-Fehler: {msg.get('data', {}).get('message')}")
        threading.Thread(target=monitor, daemon=True).start()

    # -- Verbinden (blockiert; läuft in einem Worker-Thread der GUI) ---------
    def connect(self, report):
        self.status = "connecting"
        report("connecting", "Verbinde mit TV ...")
        try:
            self.ws = websocket.create_connection(
                self._url(), sslopt={"cert_reqs": ssl.CERT_NONE}, timeout=5)
        except Exception as e:
            self.status = "error"
            report("error", f"Verbindung fehlgeschlagen: {e}")
            return False

        self.q = self._start_reader()

        if self.token:
            # Bereits erlaubt: kurz lauschen, dann verbunden
            end = time.time() + 3
            while time.time() < end:
                try:
                    raw = self.q.get(timeout=0.5)
                except queue.Empty:
                    continue
                if raw is None:
                    self.status = "disconnected"
                    report("disconnected", "Verbindung beendet.")
                    return False
                try:
                    msg = json.loads(raw)
                except json.JSONDecodeError:
                    continue
                if msg.get("event") == "ms.error":
                    report("info", f"TV-Fehler: {msg.get('data', {}).get('message')}")
            self.status = "connected"
            report("connected", "Verbunden - bereit.")
            self._start_monitor(report)
            return True

        # Ohne Token: TV zeigt Pop-up "Gerät erlauben?" -> auf Bestätigung warten
        self.status = "waiting"
        report("waiting", "Bitte am TV bestätigen ('Gerät erlauben?') - das kann dauern!")
        deadline = time.time() + self.listen
        while time.time() < deadline:
            try:
                raw = self.q.get(timeout=0.5)
            except queue.Empty:
                continue
            if raw is None:
                self.status = "disconnected"
                report("disconnected", "Verbindung beendet.")
                return False
            try:
                msg = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if msg.get("event") == "ms.channel.connect":
                data = msg.get("data", {})
                tok = data.get("token")
                if tok:
                    self._save_token(tok)
                self.status = "connected"
                report("connected", "TV hat uns erlaubt - verbunden & Token gespeichert.")
                self._start_monitor(report)
                return True
            if msg.get("event") == "ms.error":
                self.status = "error"
                report("error", f"TV-Fehler: {msg.get('data', {}).get('message')}")
                return False

        # Timeout ohne Bestätigung
        self.status = "error"
        report("error", "Keine Bestätigung am TV (Timeout). Bitte 'TV verbinden' wiederholen.")
        try:
            self.ws.close()
        except Exception:
            pass
        self.ws = None
        self.q = None
        return False

    # -- Taste senden --------------------------------------------------------
    def send_key(self, key: str):
        if self.status != "connected" or self.ws is None:
            return False
        cmd = {
            "method": "ms.remote.control",
            "params": {
                "Cmd": "Click",
                "DataOfCmd": key,
                "Option": "false",
                "TypeOfRemote": "SendRemoteKey",
            },
        }
        try:
            with self._lock:
                self.ws.send(json.dumps(cmd))
            return True
        except Exception:
            self.status = "disconnected"
            return False

    # -- TV-App starten (REST, Port 8001) -----------------------------------
    def launch_app(self, appid: str):
        """Startet eine TV-App per HTTP-POST auf :8001 (bewährt 23.12.2026).
        Gibt (ok, info) zurück - info ist die TV-Antwort oder eine Fehlermeldung.
        Läuft in einem Worker-Thread der GUI (blockiert bis ~8 s)."""
        url = f"http://{self.ip}:{PORT_REST}/api/v2/applications/{quote(appid, safe='')}"
        req = urllib.request.Request(url, method="POST", data=b"")
        try:
            with urllib.request.urlopen(req, timeout=8) as resp:
                body = resp.read().decode(errors="replace").strip()
                return resp.status == 200, body or "leere Antwort"
        except urllib.error.HTTPError as e:
            return False, f"HTTP {e.code} - App-ID nicht installiert/ungültig?"
        except Exception as e:
            return False, f"TV nicht erreichbar: {e}"

    # -- Trennen -------------------------------------------------------------
    def disconnect(self):
        try:
            if self.ws:
                self.ws.close()
        except Exception:
            pass
        self.ws = None
        self.q = None
        self.status = "disconnected"

