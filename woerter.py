"""Wörterbuch und deutscher Wort-Parser: Text rein, Bauplan für Dinge raus."""
import copy, difflib, functools, re
from pathlib import Path

DATEN = Path(__file__).parent / 'daten'
UMLAUT = str.maketrans({'ä': 'ae', 'ö': 'oe', 'ü': 'ue', 'ß': 'ss', 'é': 'e', 'è': 'e', 'ê': 'e', 'ñ': 'n'})
FUELL = {'ein', 'eine', 'einen', 'einem', 'einer', 'eines', 'der', 'die', 'das', 'den', 'dem', 'des', 'n', 'nen', 'ne',
         'mein', 'meine', 'dein', 'deine', 'bitte', 'sehr', 'ganz', 'richtig', 'mal', 'noch', 'so', 'super', 'extrem', 'ultra', 'echt', 'total', 'ziemlich', 'bisschen', 'etwas', 'besonders', 'wirklich', 'sau', 'uebel', 'ur', 'verdammt', 'ist', 'sind'}
# Verstärker und Farbtöne, die direkt am Adjektiv kleben: stockbesoffen, dunkelrot, blitzschnell.
VORSILBEN = ('dunkel', 'hell', 'knall', 'neon', 'super', 'mega', 'ultra', 'stock', 'tief', 'feuer', 'gras', 'schnee', 'pech', 'stink', 'sau', 'rotz', 'blitz', 'dauer', 'halb', 'voll', 'hoch',
             'schwer', 'extra', 'ober', 'himmel', 'blut', 'zitronen', 'brand', 'eis', 'stein', 'total', 'ur', 'hyper', 'leicht', 'schwerst')
ZAHLEN = {'zwei': 2, 'drei': 3, 'vier': 4, 'fuenf': 5, 'sechs': 6, 'paar': 3, 'viele': 5, 'mehrere': 3, 'zehn': 6}
# Explizites wird im Spiel zum Gag: Es erscheint nur ein Zensurbalken.
EXPLIZIT = {'penis', 'schwanz', 'pimmel', 'dildo', 'vibrator', 'vagina', 'muschi', 'fotze', 'titten', 'titte', 'brueste', 'busen',
            'arsch', 'hintern', 'nippel', 'sex', 'porno', 'sperma', 'orgasmus', 'stripper', 'stripperin',
            'domina', 'nutte', 'sexpuppe', 'gangbang', 'hoden', 'eier dick', 'blowjob', 'nackte', 'nackter'}
GESPERRT = {'hakenkreuz', 'nazi', 'hitler', 'kind', 'kinder', 'baby', 'saeugling', 'schulkind', 'teenager', 'junge', 'maedchen',
            'minderjaehrige', 'minderjaehriger', 'toddler', 'kleinkind'}
# Diese Eigenschaften wandern bei Zusammensetzungen (Hanf+Hund) vom vorderen Wort mit.
MITNEHMEN = {'weed', 'essbar', 'trinkbar', 'heiss', 'eis', 'strom', 'explosiv', 'gift', 'licht', 'magisch', 'waffe', 'schuss', 'alkohol',
             'musik', 'metall', 'geld', 'trip', 'liebe', 'heilt', 'feder', 'magnet', 'weltraum', 'suess', 'stinkt', 'gruselig',
             'tanz', 'wasser', 'schub', 'kifft', 'polizei', 'technik', 'stachel', 'rauch', 'schlaf', 'fliegt', 'tarnung'}
BUNT = ['#ff4f7b', '#ff9a3b', '#ffe14d', '#5cd65c', '#4ab8ff', '#a06bff']

def norm(s):
    return re.sub(r'[^a-z0-9]', '', str(s).lower().translate(UMLAUT))

def tokens(s):
    return [t for t in (norm(x) for x in re.split(r'[\s\-_,.!?]+', str(s))) if t]

def tagset(basis, text):
    t = set(basis)
    for x in text.split():
        if x.startswith('-'): t.discard(x[1:])
        else: t.add(x.lstrip('+'))
    return t

def _lade_elemente():
    lex, liste = {}, []
    for datei in sorted(DATEN.glob('elemente*.txt')):
        vor = ['kasten', '#888', '50x50', set()]
        for zeile in datei.read_text('utf-8').splitlines():
            if not zeile.strip() or zeile.startswith(';'): continue
            if zeile.startswith('#'):
                f = (zeile[1:].split('|') + [''] * 4)[:4]
                vor = [f[0], f[1], f[2], set(f[3].split())]
                continue
            f = (zeile.split('|') + [''] * 5)[:5]
            namen = f[0].split('/')
            w, h = map(int, (f[3] or vor[2]).split('x'))
            d = {'name': namen[0], 'd': f[1] or vor[0], 'c': (f[2] or vor[1]), 'w': w, 'h': h, 'tags': tagset(vor[3], f[4])}
            liste.append(d)
            for n in namen: lex.setdefault(norm(n), d)
    return lex, liste

def _lade_adjektive():
    lex = {}
    for zeile in (DATEN / 'adjektive.txt').read_text('utf-8').splitlines():
        if not zeile.strip() or zeile.startswith(';'): continue
        f = zeile.split('|'); a = {'+': set(), '-': set()}
        for feld in f[1:]:
            for x in feld.split():
                if '=' in x:
                    k, v = x.split('=', 1); a[k] = float(v) if k in ('k', 'b', 'h', 'hp') else v
                elif x[0] in '+-': a[x[0]].add(x[1:])
        for n in f[0].split('/'): lex.setdefault(norm(n), a)
    return lex

LEXIKON, ELEMENTE = _lade_elemente()
ADJEKTIVE = _lade_adjektive()
EIGENE = {}   # von den Spielern gebastelte Wörter, wird vom Server gefüllt

def nachschlagen(k): return EIGENE.get(k) or LEXIKON.get(k)

@functools.lru_cache(2048)
def _formen(w):
    """Mögliche Grundformen eines gebeugten Nomens."""
    aus = [w]
    for e in ('n', 'e', 'en', 's', 'er', 'es', 'nen', 'ern'):
        if w.endswith(e) and len(w) - len(e) >= 3: aus.append(w[:-len(e)])
    for x in list(aus):
        for a, b in (('aeu', 'au'), ('ae', 'a'), ('oe', 'o'), ('ue', 'u')):
            if a in x: aus.append(x.replace(a, b, 1))
    return tuple(dict.fromkeys(aus))

def nomen(w):
    for f in _formen(w):
        if (d := nachschlagen(f)): return d
    return None

def adjektiv(w):
    for e in ('', 'e', 'er', 'es', 'en', 'em', 'r', 's', 'n', 'm', 'ere', 'erer', 'eres', 'eren', 'ste', 'ster', 'stes', 'sten', 'este', 'ester', 'esten'):
        if w.endswith(e) and len(w) > len(e) + 2 and (a := ADJEKTIVE.get(w[:len(w) - len(e)])): return a
    for v in VORSILBEN:
        if w.startswith(v) and len(w) > len(v) + 2 and (a := adjektiv(w[len(v):])):
            if v in ('dunkel', 'hell') and str(a.get('c', '')).startswith('#'): return {**a, 'c': _ton(a['c'], -45 if v == 'dunkel' else 55)}
            return a
    return None

def _ton(c, d): return '#' + ''.join(f'{max(0, min(255, int(c[i:i + 2], 16) + d)):02x}' for i in (1, 3, 5))

def mit_option(form, opts):
    """'mensch.bart:Text' + 'sonne' -> 'mensch.bart+sonne:Text' (Zeichenoptionen, siehe zeichnen.js)"""
    kopf, _, text = form.partition(':'); f, _, alt = kopf.partition('.')
    neu = [o for o in alt.split('+') if o] + [o for o in opts.split('+') if o]
    return f + '.' + '+'.join(dict.fromkeys(neu)) + (':' + text if text else '')

def _faerbe(d, farbe):
    c = d['c'].split()
    if farbe == 'bunt':
        s = sum(map(ord, d['name'])); c = [BUNT[(s + i * 2) % 6] for i in range(max(2, len(c)))]
    else: c[0] = farbe
    d['c'] = ' '.join(c)

def mit_adjektiv(d, a):
    k = a.get('k', 1)
    d['w'] *= k * a.get('b', 1); d['h'] *= k * a.get('h', 1)
    d['tags'] = (d['tags'] | a['+']) - a['-']
    d['hp'] = d.get('hp', 1) * a.get('hp', 1)
    if 'c' in a: _faerbe(d, a['c'])
    form = d['d'].partition(':')[0].partition('.')[0]
    if 'o' in a: d['d'] = mit_option(d['d'], a['o'])                      # sieht man an jedem Ding
    if form in a: d['d'] = mit_option(d['d'], a[form])                    # nur an Menschen bzw. Tieren
    if 'haar' in a and form == 'mensch': d['c'] = ' '.join((d['c'].split() + ['#33415c', '#e9b489', '#3a2417'][len(d['c'].split()) - 1:])[:3] + [a['haar']])
    if 'st' in a: d.setdefault('st', []).append(a['st'])

def mit_nomen(d, m):
    d['tags'] |= m['tags'] & MITNEHMEN
    _faerbe(d, m['c'].split()[0])

def zusammensetzung(w):
    """Hanfhund -> (Hund, Hanf). Der längste bekannte hintere Teil gewinnt."""
    for i in range(3, len(w) - 2):
        kopf = nomen(w[i:])
        if not kopf: continue
        vorne = w[:i]
        for v in (vorne, *(vorne[:-len(f)] for f in ('s', 'n', 'en', 'es', 'e') if vorne.endswith(f))):
            if len(v) < 3: continue
            if v in ADJEKTIVE: return kopf, ('a', ADJEKTIVE[v])
            if (m := nachschlagen(v)): return kopf, ('n', m)
    return None

def _eins(text, roh):
    tk = [t for t in tokens(text) if t not in FUELL or nachschlagen(norm(text))]
    if not tk: return {'fehler': 'Schreib ein Wort, z. B. „fliegender Döner“.'}
    zahl = 1
    if tk[0] in ZAHLEN: zahl = ZAHLEN[tk.pop(0)]
    elif tk[0].isdigit() and len(tk) > 1: zahl = max(1, min(6, int(tk.pop(0)[:3])))
    if not tk: return {'fehler': 'Und wovon?'}
    if any(t in GESPERRT for t in tk): return {'fehler': 'Das gibt’s bei Highnauts nicht.'}
    while len(tk) > 1 and adjektiv(tk[-1]) and not nachschlagen(tk[-1]): tk.insert(0, tk.pop())      # "Hund rot"
    basis, rest, modi = None, [], []
    if any(t in EXPLIZIT for t in tk): basis, rest = LEXIKON['zensurbalken'], []
    else:
        for i in range(len(tk)):                       # längster mehrteiliger Name zuerst
            basis = nachschlagen(''.join(tk[i:])) or (nomen(tk[i]) if i == len(tk) - 1 else None)
            if basis: rest = tk[:i]; break
        if not basis and (z := zusammensetzung(tk[-1])): basis, m = z; modi.append(m); rest = tk[:-1]
    if not basis:
        return {'unbekannt': roh.strip()[:40], 'vorschlaege': aehnlich(tk[-1])}
    d = copy.deepcopy(basis); d['name'] = basis['name']; ignoriert = []
    for t in rest:
        if (a := adjektiv(t)): modi.append(('a', a))
        elif (m := nomen(t)): modi.append(('n', m))
        else: ignoriert.append(t)
    for art, m in modi: (mit_adjektiv if art == 'a' else mit_nomen)(d, m)
    if modi: d['name'] = ' '.join(x for x in roh.split() if norm(x) not in FUELL and norm(x) not in ZAHLEN and not x.isdigit())[:40]
    d['basis'] = basis['name']
    d['w'] = round(max(10, min(900, d['w']))); d['h'] = round(max(10, min(520, d['h'])))
    return {'dinge': [d] + [copy.deepcopy(d) for _ in range(zahl - 1)], 'ignoriert': ignoriert}

def verstehe(text):
    """'zwei brennende Hunde und ein Bier' -> {'dinge': [...]} oder {'unbekannt', 'vorschlaege'}"""
    text = re.sub(r'\s+', ' ', str(text))[:80].strip()
    if (d := nachschlagen(norm(text))): return _eins(text, text)
    dinge, ign = [], []
    if (m := re.fullmatch(r'(.+?)\s+(?:ist|sind)\s+(.+)', text, flags=re.I)): text = re.sub(r'\s+und\s+|,', ' ', m[2], flags=re.I) + ' ' + m[1]
    offen = ''
    for teil in re.split(r'\s+(?:und|\+|&)\s+', text, flags=re.I)[:6]:
        w = [t for t in tokens(teil) if t not in FUELL]
        if w and all(adjektiv(t) and not nachschlagen(t) for t in w): offen += teil + ' '; continue    # "großer und böser Hund"
        teil, offen = offen + teil, ''
        haupt, *mit = re.split(r'\s+mit\s+', teil, maxsplit=1, flags=re.I)
        r = _eins(haupt, haupt)
        if 'dinge' not in r: return r
        if mit:
            for t in tokens(mit[0]):
                if (m := nomen(t)):
                    for d in r['dinge']: d['tags'] |= m['tags'] & MITNEHMEN; d['name'] = teil[:40]
        dinge += r['dinge']; ign += r['ignoriert']
    if not dinge: return {'fehler': 'Und was genau? Da fehlt noch das Ding.'}
    return {'dinge': dinge[:6], 'ignoriert': ign}

def aehnlich(w):
    k = difflib.get_close_matches(w, list(LEXIKON) + list(EIGENE), 3, .72)
    return list(dict.fromkeys(nachschlagen(x)['name'] for x in k))

def bastle(name, vorlage, farben, groesse, tags):
    """Eigenes Element aus bekannter Form, Farben und Eigenschaften."""
    v = nomen(norm(vorlage)); k = norm(name)
    if not v: raise ValueError('Die Vorlage kenne ich nicht.')
    if not 2 <= len(k) <= 40: raise ValueError('Der Name braucht 2 bis 40 Zeichen.')
    if any(t in GESPERRT or t in EXPLIZIT for t in [k, *tokens(name)]): raise ValueError('Diesen Namen nehmen wir nicht.')
    c = v['c'].split()
    for i, f in enumerate(farben[:2]):
        if re.fullmatch(r'#[0-9a-fA-F]{6}', str(f)):
            if i < len(c): c[i] = f
            else: c.append(f)
    g = max(.3, min(3, float(groesse)))
    return {'name': re.sub(r'\s+', ' ', re.sub(r'[<>|/]', '', str(name))).strip()[:40], 'd': v['d'], 'c': ' '.join(c),
            'w': round(min(700, v['w'] * g)), 'h': round(min(460, v['h'] * g)), 'tags': {t for t in tags if t in BASTELTAGS}}

BASTELTAGS = {'lebt': 'lebt', 'mensch': 'ist ein Mensch', 'tier': 'ist ein Tier', 'feind': 'ist böse', 'treu': 'folgt euch', 'fliegt': 'fliegt', 'schwimmt': 'schwimmt',
              'essbar': 'essbar', 'trinkbar': 'trinkbar', 'weed': 'macht high', 'alkohol': 'macht betrunken', 'trip': 'macht Trip', 'schub': 'macht schnell',
              'heilt': 'heilt', 'gift': 'giftig', 'waffe': 'Waffe', 'schuss': 'schießt', 'heiss': 'heiß / Feuer', 'brennbar': 'brennbar', 'explosiv': 'explosiv',
              'eis': 'eiskalt', 'wasser': 'Wasser', 'strom': 'Strom', 'licht': 'leuchtet', 'musik': 'macht Musik', 'fahrzeug': 'fahrbar', 'luft': 'fliegbar',
              'fest': 'betretbar', 'feder': 'federt', 'sitz': 'Sitzplatz', 'kleidung': 'Kleidung', 'geld': 'wertvoll', 'cool': 'cool', 'magisch': 'magisch',
              'metall': 'aus Metall', 'schwer': 'schwer', 'liebe': 'verbreitet Liebe', 'mikro': 'Mikrofon', 'schluessel': 'Schlüssel'}

def wortliste():
    return sorted({d['name'] for d in ELEMENTE} | {d['name'] for d in EIGENE.values()}, key=norm)
