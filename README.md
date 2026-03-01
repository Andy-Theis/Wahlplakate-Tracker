# 🗺️ SPD Plakat-Tracker

Eine Echtzeit-Karten-App für den Wahlkampf. Helfer können Plakat-Standorte markieren und den Status live mit allen anderen Helfern teilen.

![Python](https://img.shields.io/badge/Python-3.8+-blue)
![Lizenz](https://img.shields.io/badge/Lizenz-MIT-yellow)

---

## 📱 Was kann die App?

- **Plakat aufgehängt** → Grünen Marker auf der Karte setzen
- **Plakat fehlt** → Roten Marker setzen damit ein Helfer nachfährt
- **Status ändern** → Marker antippen und von "hängt" zu "fehlt" wechseln
- **Live-Updates** → Alle Helfer sehen Änderungen automatisch alle 10 Sekunden
- **GPS** → Springt automatisch zum eigenen Standort
- **Notizen** → z.B. "Laterne vor der Bäckerei" zum Marker hinzufügen

---

## 🚀 Installation & Start

### Voraussetzungen
- Python 3.8 oder neuer
- Kein weiteres Paket nötig – alles ist in Python eingebaut

### 1. Repository herunterladen
```bash
git clone https://github.com/DEIN-USERNAME/spd-plakat-tracker.git
cd spd-plakat-tracker
```

### 2. Server starten
```bash
python3 server.py
```

### 3. App öffnen
Im Browser aufrufen:
```
http://localhost:5000
```

---

## 🌐 Für den echten Einsatz (alle Helfer erreichbar)

Damit Helfer die unterwegs sind (nicht im WLAN) die App nutzen können, muss der Server öffentlich erreichbar sein.

### Empfehlung: Hetzner Cloud Server (~4€/Monat)
1. Server bei [hetzner.com](https://hetzner.com) mieten (Ubuntu 24.04, CX22)
2. Dateien per MobaXterm hochladen
3. Server starten:
```bash
nohup python3 server.py &
```
4. Alle Helfer rufen `http://DEINE-SERVER-IP:5000` im Handy-Browser auf

---

## 📁 Projektstruktur

```
spd-plakat-tracker/
├── server.py          # Backend – Python Webserver + SQLite Datenbank
├── README.md          # Diese Datei
├── .gitignore         # Schließt die Datenbank aus dem Repository aus
└── static/
    └── index.html     # Frontend – die App im Browser
```

---

## 🗄️ Datenbank

Alle Marker werden lokal in `plakate.db` (SQLite) gespeichert. Diese Datei wird automatisch beim ersten Start erstellt und ist im `.gitignore` ausgeschlossen – echte Standortdaten landen also nie im Repository.

### Daten exportieren:
```bash
sqlite3 -csv -header plakate.db "SELECT * FROM plakate;" > export.csv
```

### Alle Marker löschen:
```bash
python3 -c "import sqlite3; conn = sqlite3.connect('plakate.db'); conn.execute('DELETE FROM plakate'); conn.commit(); print('Fertig!')"
```

---

## 🔧 Technischer Stack

| Bereich | Technologie |
|---|---|
| Backend | Python 3 (nur Standardbibliothek) |
| Datenbank | SQLite3 (in Python eingebaut) |
| Frontend | HTML, CSS, JavaScript (Vanilla) |
| Karte | [Leaflet.js](https://leafletjs.com) + [OpenStreetMap](https://openstreetmap.org) |
| Schrift | Barlow (Google Fonts) |

---

## API

| Methode | Pfad | Beschreibung |
|---|---|---|
| `GET` | `/api/plakate` | Alle Marker abrufen |
| `POST` | `/api/plakate` | Marker erstellen oder aktualisieren |
| `DELETE` | `/api/plakate/:id` | Marker löschen |

---

## 📄 Lizenz

MIT License – frei verwendbar und anpassbar.
