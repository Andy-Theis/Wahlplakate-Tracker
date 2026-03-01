#!/usr/bin/env python3
"""
SPD Plakat-Tracker – Backend Server
Startet einen lokalen Webserver auf Port 5000.
Alle Plakat-Standorte werden in einer SQLite-Datenbank gespeichert.
"""

import sqlite3
import json
import os
from datetime import datetime
from http.server import HTTPServer, SimpleHTTPRequestHandler
import urllib.parse
import threading

DB_PATH = os.path.join(os.path.dirname(__file__), "plakate.db")
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
PORT = 5000


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS plakate (
            id TEXT PRIMARY KEY,
            lat REAL NOT NULL,
            lng REAL NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('positiv','negativ')),
            notiz TEXT DEFAULT '',
            erstellt_am TEXT NOT NULL,
            geaendert_am TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def get_all():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM plakate ORDER BY geaendert_am DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def upsert_marker(data):
    conn = sqlite3.connect(DB_PATH)
    now = datetime.utcnow().isoformat()
    conn.execute("""
        INSERT INTO plakate (id, lat, lng, status, notiz, erstellt_am, geaendert_am)
        VALUES (:id, :lat, :lng, :status, :notiz, :now, :now)
        ON CONFLICT(id) DO UPDATE SET
            status = excluded.status,
            notiz  = excluded.notiz,
            geaendert_am = excluded.geaendert_am
    """, {**data, "now": now})
    conn.commit()
    conn.close()


def delete_marker(marker_id):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DELETE FROM plakate WHERE id = ?", (marker_id,))
    conn.commit()
    conn.close()


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=STATIC_DIR, **kwargs)

    def log_message(self, format, *args):
        print(f"  [{datetime.now().strftime('%H:%M:%S')}] {format % args}")

    def send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)

        if parsed.path == "/api/plakate":
            self.send_json(get_all())

        elif parsed.path == "/" or parsed.path == "/index.html":
            # Serve the main HTML file
            index_path = os.path.join(STATIC_DIR, "index.html")
            with open(index_path, "rb") as f:
                content = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        else:
            super().do_GET()

    def do_POST(self):
        if self.path == "/api/plakate":
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length))
            required = {"id", "lat", "lng", "status"}
            if not required.issubset(body.keys()):
                self.send_json({"error": "Fehlende Felder"}, 400)
                return
            body.setdefault("notiz", "")
            upsert_marker(body)
            self.send_json({"ok": True})
        else:
            self.send_json({"error": "Not found"}, 404)

    def do_DELETE(self):
        if self.path.startswith("/api/plakate/"):
            marker_id = self.path.split("/")[-1]
            delete_marker(marker_id)
            self.send_json({"ok": True})
        else:
            self.send_json({"error": "Not found"}, 404)


if __name__ == "__main__":
    init_db()
    server = HTTPServer(("0.0.0.0", PORT), Handler)
    print(f"""
╔══════════════════════════════════════════════╗
║        SPD Plakat-Tracker – Backend          ║
╠══════════════════════════════════════════════╣
║  ✅ Server läuft auf http://localhost:{PORT}   ║
║  📱 Im Netzwerk: http://<deine-IP>:{PORT}     ║
║  🗄️  Datenbank:  plakate.db                  ║
║  ⛔ Stoppen mit: Strg+C                       ║
╚══════════════════════════════════════════════╝
""")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Server gestoppt.")
