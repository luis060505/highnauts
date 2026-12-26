# Highnauts

Ein Koop-Wortspiel für zwei: Wort eintippen, Ding erscheint, Chaos entsteht. Für Erwachsene.

- Über 1.200 gezeichnete Dinge, rund 2.700 Wörter und über 350 Adjektive, frei kombinierbar: „riesiger brennender Hund“, „Hanfkatze“, „drei Zombies und ein Panzer“.
- Kampf: Kombos, Nah- und Schusswaffen mit Magazin, Ausweichrolle, Weste, Fahndungssterne, Wellen mit Endboss und auf Wunsch Duelle.
- Ein Nutzen-Knopf für alles: rauchen, trinken, ernten, knacken, reingehen. Über 30 Dienste im Viertel gegen Spielgeld.
- Unbekannte Wörter bastelt ihr im Spiel selbst (Form, Farben, Eigenschaften). Sie gelten danach für beide.
- 10 Missionen, die nur laufen, wenn **Luis und Jimmy** beide online sind. Dazu ein freies Spiel.
- Beide Figuren sind frei anpassbar und am Konto gespeichert.
- Keine Bild- oder Tondateien im Spiel: Alles wird per Code gezeichnet und erzeugt.

## Installation

Voraussetzung: Docker mit Compose und ein Reverse-Proxy (z. B. Caddy) im externen Docker-Netz `proxy`.

```bash
docker compose up -d --build
```

Konten anlegen (fragt beide Passwörter verdeckt ab, je mindestens 12 Zeichen):

```bash
docker compose exec app flask --app app init-spieler
```

Eintrag für Caddy, WebSockets laufen automatisch mit:

```
highnauts.deine-domain.de {
    encode gzip
    reverse_proxy highnauts-app:8000
}
```

Passwort vergessen:

```bash
docker compose exec app flask --app app passwort-setzen jimmy
```

Der Proxy muss den ursprünglichen `Host` weiterreichen (bei Caddy Standard), sonst lehnt der Server die Live-Verbindung ab.

## Speicherung

Alles liegt im Volume `spiel-daten`: SQLite mit Konten (nur Passwort-Hashes), Aussehen, Fortschritt, eigenen Wörtern und der freien Welt, dazu der Sitzungsschlüssel. Anmeldungen halten 14 Tage. Eine Passwortänderung meldet andere Geräte ab.

## Lokal entwickeln

```bash
python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
```

```bash
flask --app app init-spieler
```

```bash
COOKIE_SECURE=0 gunicorn --threads 16 app:app
```

```bash
python -m unittest discover tests
```

## Aufbau

| Datei | Inhalt |
|---|---|
| `daten/elemente*.txt` | Wörterbuch: `Name/Synonym\|form.option\|farben\|BxH\|eigenschaften` |
| `daten/adjektive.txt` | Adjektive und ihre Wirkung |
| `woerter.py` | Deutscher Parser, Zusammensetzungen, eigene Wörter |
| `spiel.py` | Simulation und Regeln (30 Schritte/s, max. 80 Dinge) |
| `aktionen.py` | Kämpfen, Benutzen, Dienste, Wellen, Fahndung |
| `dienste.py` | Angebote, Preise, Sprüche, Startviertel, Gegnerwellen |
| `missionen.py` | Missionen und freie Welt |
| `app.py` | Konten, Speicherung, Live-Verbindung |
| `static/zeichnen.js` | Zeichenbaukasten für alle Dinge |
| `static/figur.js`, `ton.js`, `spiel.js` | Spielfiguren, Klang, Steuerung und Anzeige |
| `static/aktion.js` | Animationen, Kampfsteuerung, Dienst-Fenster |
