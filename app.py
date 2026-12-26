"""Highnauts: Konten, Speicherstand und Live-Verbindung für genau zwei Spieler."""
import functools, json, os, re, secrets, sqlite3, threading, time
from contextlib import contextmanager
from datetime import timedelta
from pathlib import Path
from urllib.parse import urlparse

import click
from flask import Flask, abort, jsonify, request, send_file, session
from flask_sock import Sock
from simple_websocket import ConnectionClosed
from werkzeug.security import check_password_hash, generate_password_hash

import spiel, woerter
from missionen import MISSIONEN

ROOT = Path(__file__).parent
DATA = Path(os.environ.get('DATA_DIR', ROOT / 'data')); DATA.mkdir(parents=True, exist_ok=True)
schluessel = DATA / 'secret'
if not schluessel.exists():
    try:
        with os.fdopen(os.open(schluessel, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'w') as f: f.write(secrets.token_hex(32))
    except FileExistsError: pass

app = Flask(__name__, static_folder='static')
app.config.update(SECRET_KEY=schluessel.read_text(), MAX_CONTENT_LENGTH=64 * 1024, SESSION_COOKIE_NAME='highnauts',
                  SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax', SESSION_COOKIE_SECURE=os.environ.get('COOKIE_SECURE', '1') == '1',
                  PERMANENT_SESSION_LIFETIME=timedelta(days=14), SOCK_SERVER_OPTIONS={'ping_interval': 20, 'max_message_size': 4096})
sock = Sock(app)
SPIELER = spiel.SPIELER
STANDARD = {
    'luis': dict(haut='#e0a880', haar='#17131f', frisur='mittel', bart='schnurr', oben='hemd', obenfarbe='#f4f0ff', hose='anzug', hosenfarbe='#22242e', schuhe='#7a3f22', kopf='nix', kopffarbe='#22242e', brille='sonne', kette='gold', extra='nix'),
    'jimmy': dict(haut='#dba27a', haar='#6a4022', frisur='mittel', bart='baby', oben='puffer', obenfarbe='#23262f', hose='jogger', hosenfarbe='#2f3340', schuhe='#f4f6ff', kopf='nix', kopffarbe='#22242e', brille='nix', kette='silber', extra='bauchtasche')}

@contextmanager
def db():
    c = sqlite3.connect(DATA / 'highnauts.sqlite', timeout=15); c.row_factory = sqlite3.Row; c.execute('PRAGMA foreign_keys=ON')
    try:
        with c: yield c
    finally: c.close()

with db() as c:
    c.executescript('''
    CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, password TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'member',
        version INTEGER NOT NULL DEFAULT 0, aussehen TEXT NOT NULL DEFAULT '{}');
    CREATE TABLE IF NOT EXISTS attempts(key TEXT PRIMARY KEY, count INTEGER NOT NULL, since REAL NOT NULL);
    CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS geschafft(level INTEGER PRIMARY KEY, am REAL NOT NULL);
    CREATE TABLE IF NOT EXISTS entdeckt(user TEXT NOT NULL, wort TEXT NOT NULL, PRIMARY KEY(user, wort)) WITHOUT ROWID;
    CREATE TABLE IF NOT EXISTS eigene(k TEXT PRIMARY KEY, von TEXT NOT NULL, daten TEXT NOT NULL);''')
    for r in c.execute('SELECT * FROM eigene'):
        d = json.loads(r['daten']); d['tags'] = set(d['tags']); woerter.EIGENE[r['k']] = d

def meta(key, value=None):
    with db() as c:
        if value is not None: c.execute('INSERT INTO meta VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value', (key, value)); return
        r = c.execute('SELECT value FROM meta WHERE key=?', (key,)).fetchone(); return r and r['value']
def sieg(level):
    with db() as c: c.execute('INSERT OR IGNORE INTO geschafft VALUES(?,?)', (level, time.time()))
gemerkt = set()
def entdeckt(name, wort):
    if (name, wort) in gemerkt: return
    gemerkt.add((name, wort))
    with db() as c: c.execute('INSERT OR IGNORE INTO entdeckt VALUES(?,?)', (name, wort))

welt = spiel.Welt(json.loads(meta('sandbox') or '[]'), lambda d: meta('sandbox', json.dumps(d, ensure_ascii=False)), sieg, entdeckt,
                   json.loads(meta('konto') or '{}'), lambda d: meta('konto', json.dumps(d)), viertel=meta('sandbox') in (None, '', '[]'))
if not meta('babyface'):                                          # einmalig: Jimmy trägt keinen Bart, auch nicht im schon gespeicherten Aussehen
    with db() as c:
        if (r := c.execute("SELECT aussehen FROM users WHERE name='jimmy'").fetchone()) and (a := json.loads(r['aussehen'])).get('bart') == 'voll':
            c.execute("UPDATE users SET aussehen=? WHERE name='jimmy'", (json.dumps({**a, 'bart': 'baby'}),))
    meta('babyface', '1')
with db() as c: welt.geschafft = {r['level'] for r in c.execute('SELECT level FROM geschafft')}
start_sperre = threading.Lock(); laeuft = False
def starte_welt():
    global laeuft
    with start_sperre:
        if not laeuft: laeuft = True; threading.Thread(target=welt.laufen, daemon=True).start()

# ---------- Sitzung und Schutz ----------
OFFEN = {'login.js', 'stil.css', 'manifest.webmanifest', 'symbol.svg', 'symbol-192.png', 'symbol-512.png'}
@app.before_request
def sitzung_pruefen():
    if session.get('uid'):
        with db() as c: u = c.execute('SELECT * FROM users WHERE id=?', (session['uid'],)).fetchone()
        if not u or session.get('version') != u['version']: session.clear()
    if request.endpoint == 'static' and not session.get('uid') and request.view_args.get('filename') not in OFFEN: abort(401, 'Bitte anmelden.')
@app.before_request
def csrf():
    if request.method in ('POST', 'PUT', 'PATCH', 'DELETE') and not secrets.compare_digest(request.headers.get('X-CSRF-Token', ''), session.get('csrf', 'fehlt')):
        abort(403, 'Die Sitzung ist abgelaufen. Bitte Seite neu laden.')
@app.after_request
def kopf(r):
    r.headers.update({'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'no-referrer', 'X-Frame-Options': 'DENY',
        'Content-Security-Policy': "default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; connect-src 'self' ws: wss:; object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'"})
    r.headers['Cache-Control'] = 'private, no-cache' if request.endpoint == 'static' else 'private, no-store'
    r.headers['Vary'] = 'Cookie'
    return r
for code in (400, 401, 403, 404, 409, 413, 429): app.register_error_handler(code, lambda e: (jsonify(error=e.description), e.code))
def geschuetzt(fn):
    @functools.wraps(fn)
    def w(*a, **k):
        if not session.get('uid'): abort(401, 'Bitte anmelden.')
        return fn(*a, **k)
    return w
def daten():
    j = request.get_json(silent=True)
    if not isinstance(j, dict): abort(400, 'Ungültige Anfrage.')
    return j

@app.get('/')
def index(): return send_file(ROOT / 'static' / ('spiel.html' if session.get('uid') else 'login.html'))
@app.get('/api/session')
def aktuell(): session.setdefault('csrf', secrets.token_hex(32)); return jsonify(user=session.get('name'), role=session.get('role'), csrf=session['csrf'])

def gebremst(c, keys):
    jetzt = time.time()
    for k, limit in keys:
        a = c.execute('SELECT * FROM attempts WHERE key=?', (k,)).fetchone()
        if a and jetzt - a['since'] < 900 and a['count'] >= limit: abort(429, 'Zu viele Versuche. Bitte in 15 Minuten erneut probieren.')
def fehlversuch(c, keys):
    j = time.time()
    for k, _ in keys: c.execute('INSERT INTO attempts VALUES(?,1,?) ON CONFLICT(key) DO UPDATE SET count=CASE WHEN ?-since>900 THEN 1 ELSE count+1 END, since=CASE WHEN ?-since>900 THEN ? ELSE since END', (k, j, j, j, j))
    c.commit()
DUMMY = generate_password_hash('gibt-es-nicht')
@app.post('/api/login')
def login():
    j = daten(); name = str(j.get('name', '')).strip().lower()[:40]; keys = [('global', 50), ('user:' + name, 10)]
    with db() as c:
        gebremst(c, keys); u = c.execute('SELECT * FROM users WHERE name=?', (name,)).fetchone()
        if not check_password_hash(u['password'] if u else DUMMY, str(j.get('password', ''))[:300]) or not u:
            fehlversuch(c, keys); abort(401, 'Name oder Passwort stimmt nicht.')
        c.execute('DELETE FROM attempts WHERE key=?', ('user:' + name,))
    session.clear(); session.update(uid=u['id'], name=u['name'], role=u['role'], version=u['version'], csrf=secrets.token_hex(32)); session.permanent = True
    return jsonify(user=u['name'], csrf=session['csrf'])
@app.post('/api/logout')
def logout(): session.clear(); return jsonify(ok=True)
@app.patch('/api/passwort')
@geschuetzt
def passwort():
    j = daten(); neu = str(j.get('neu', '')); keys = [('verify:%s' % session['uid'], 10)]
    if not 12 <= len(neu) <= 256: abort(400, 'Das neue Passwort braucht 12 bis 256 Zeichen.')
    with db() as c:
        gebremst(c, keys); u = c.execute('SELECT * FROM users WHERE id=?', (session['uid'],)).fetchone()
        if not check_password_hash(u['password'], str(j.get('alt', ''))[:300]): fehlversuch(c, keys); abort(403, 'Das aktuelle Passwort stimmt nicht.')
        c.execute('UPDATE users SET password=?, version=version+1 WHERE id=?', (generate_password_hash(neu), u['id']))
    session['version'] = u['version'] + 1; return jsonify(ok=True)

# ---------- Spieldaten ----------
def aussehen_von(name):
    with db() as c: r = c.execute('SELECT aussehen FROM users WHERE name=?', (name,)).fetchone()
    return {**STANDARD.get(name, STANDARD['luis']), **(json.loads(r['aussehen']) if r else {})}
@app.get('/api/ich')
@geschuetzt
def ich():
    with db() as c:
        z = {r['user']: r['n'] for r in c.execute('SELECT user, count(*) n FROM entdeckt GROUP BY user')}
        e = [r['wort'] for r in c.execute('SELECT wort FROM entdeckt WHERE user=? ORDER BY wort', (session['name'],))]
    return jsonify(name=session['name'], csrf=session['csrf'], aussehen=aussehen_von(session['name']), entdeckt=e, zahlen=z, gesamt=len(woerter.wortliste()),
                   missionen=[dict(name=m['name'], text=m['text']) for m in MISSIONEN], basteltags=woerter.BASTELTAGS)
@app.get('/api/woerter')
@geschuetzt
def alle_woerter(): return jsonify([dict(n=d['name'], d=d['d'], c=d['c'], w=d['w'], h=d['h'], e=e) for q, e in ((woerter.EIGENE.values(), 1), (woerter.ELEMENTE, 0)) for d in list(q)])
@app.put('/api/aussehen')
@geschuetzt
def aussehen():
    j = daten(); a = aussehen_von(session['name'])
    for k in a:
        v = j.get(k)
        if isinstance(v, str) and re.fullmatch(r'#[0-9a-fA-F]{6}' if a[k].startswith('#') else r'[a-z]{2,16}', v): a[k] = v
    with db() as c: c.execute('UPDATE users SET aussehen=? WHERE id=?', (json.dumps(a), session['uid']))
    with welt.lock:
        if (p := welt.leute.get(session['name'])): p.aussehen = a; welt.ev.append(['look', p.name, a])
    return jsonify(a)
@app.post('/api/basteln')
@geschuetzt
def basteln():
    j = daten()
    try: d = woerter.bastle(j.get('name', ''), j.get('vorlage', ''), list(j.get('farben') or []), j.get('groesse', 1), list(j.get('tags') or []))
    except (ValueError, TypeError) as e: abort(400, str(e) if isinstance(e, ValueError) and 'float' not in str(e) else 'Ungültige Angaben.')
    k = woerter.norm(d['name'])
    if k in woerter.LEXIKON: abort(409, 'Das Wort gibt es schon.')
    with db() as c:
        if len(woerter.EIGENE) >= 2000: abort(409, 'Mehr als 2000 eigene Wörter gehen nicht.')
        c.execute('INSERT INTO eigene VALUES(?,?,?) ON CONFLICT(k) DO UPDATE SET von=excluded.von, daten=excluded.daten', (k, session['name'], json.dumps({**d, 'tags': sorted(d['tags'])}, ensure_ascii=False)))
    woerter.EIGENE[k] = d; return jsonify(name=d['name'])

@sock.route('/live')
def live(ws):
    herkunft = urlparse(request.headers.get('Origin', '')).netloc
    if not session.get('uid') or herkunft != request.host: ws.close(1008, 'Nicht angemeldet'); return
    starte_welt(); name = session['name']; p, aus = welt.rein(name, aussehen_von(name))
    def senden():
        try:
            while (m := aus.get()) is not None: ws.send(m)
        except (ConnectionClosed, OSError): return
        try: ws.close(4000, 'ersetzt')
        except (ConnectionClosed, OSError): pass
    threading.Thread(target=senden, daemon=True).start()
    try:
        while True:
            m = ws.receive()
            if m is None: break
            try:
                m = json.loads(m)
                if isinstance(m, dict) and welt.leute.get(name) is p and p.aus is aus: welt.nachricht(name, m)
            except (ValueError, KeyError, TypeError, OverflowError): pass
    except ConnectionClosed: pass
    finally:
        welt.geht(name, aus)
        try: aus.put_nowait(None)
        except Exception: pass

# ---------- Einrichtung ----------
def pruefe(pw):
    if not 12 <= len(pw) <= 256: raise click.ClickException('Passwörter brauchen 12 bis 256 Zeichen.')
    return generate_password_hash(pw)
@app.cli.command('init-spieler')
def init_spieler():
    """Legt luis und jimmy auf einer frischen Installation an."""
    with db() as c:
        if c.execute('SELECT 1 FROM users').fetchone(): raise click.ClickException('Es gibt schon Konten. Nutze passwort-setzen.')
    h = [pruefe(click.prompt(f'Passwort für {n}', hide_input=True, confirmation_prompt=True)) for n in SPIELER]
    with db() as c:
        for n, p in zip(SPIELER, h): c.execute('INSERT INTO users(name,password,role) VALUES(?,?,?)', (n, p, 'admin' if n == 'luis' else 'member'))
    click.echo('Fertig: luis und jimmy können sich anmelden.')
@app.cli.command('passwort-setzen')
@click.argument('name', type=click.Choice(SPIELER))
@click.password_option('--passwort', confirmation_prompt=True)
def passwort_setzen(name, passwort):
    """Setzt ein vergessenes Passwort neu und meldet alte Sitzungen ab."""
    with db() as c:
        if not c.execute('UPDATE users SET password=?, version=version+1 WHERE name=?', (pruefe(passwort), name)).rowcount: raise click.ClickException('Konto fehlt. Erst init-spieler ausführen.')
    click.echo('Passwort gesetzt.')
