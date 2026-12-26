"""Alles, was Spieler aktiv tun: Kämpfen, Benutzen, Dienstleistungen, Wellen, Fahndung. Wird in spiel.Welt eingemischt."""
import math, random
import woerter
from dienste import DIENSTE, INFOS, SPRUECHE, VIERTEL, WELLEN

ART = ('knall', 'heiss', 'eis', 'wasser', 'weed', 'liebe', 'schrumpf', 'wachs', 'beam', 'schlaf', 'tanz', 'strom', 'gift')
# Wie lange eine Handlung dauert (Sekunden). Solange läuft beim Client die passende Animation.
DAUER_TUN = {'Rauchen': 2.2, 'Trinken': 1.2, 'Essen': .9, 'Einwerfen': .7, 'Ziehen': 1., 'Heilen': .9, 'Anziehen': .6}

def ist_spieler(o): return 'spieler' in o.tags
def kosten(t, d):
    """Was ein Ding beim Verkaufen oder Einstecken bringt."""
    n = 5 + 60 * ('geld' in t) + 12 * ('weed' in t) + 30 * ('waffe' in t) + 40 * ('cool' in t) + 15 * ('technik' in t) + 25 * ('trip' in t or 'schub' in t) + 120 * ('fahrzeug' in t)
    for k, v in (('geld:1000', 1000), ('geld:500', 500), ('geld:100', 100), ('geld', 90), ('muenze', 2), ('sack:€', 250), ('barren', 300), ('edel', 220)):
        if k in d: return v
    return n
def verb_hand(t, d):
    """Was „Nutzen“ mit dem Ding in der Hand macht."""
    if 'lebt' in t: return 'Werfen'
    if 'schuss' in t: return 'Schießen'
    if any(x.startswith('dienst-') for x in t): return 'Anrufen'
    if 'wurf' in t or 'explosiv' in t: return 'Werfen'
    if t & {'weed', 'rauch'} and not t & {'essbar', 'trinkbar', 'kleidung'} and ('technik' not in t or 'rauch' in t): return 'Rauchen'
    if t & {'trinkbar', 'alkohol', 'rausch'}: return 'Trinken'
    if 'essbar' in t: return 'Einwerfen' if d.startswith(('pille', 'papier')) else 'Essen'
    if t & {'schub', 'trip'}: return 'Ziehen' if d.startswith(('haufen', 'stein')) else 'Einwerfen'
    for tag, v in (('heilt', 'Heilen'), ('magisch', 'Zaubern'), ('wasser', 'Löschen'), ('heiss', 'Anzünden'), ('schluessel', 'Knacken'), ('kleidung', 'Anziehen'), ('schutz', 'Anziehen'), ('tarnung', 'Anziehen'),
                   ('musik', 'Spielen'), ('mikro', 'Spielen'), ('waffe', 'Zuschlagen'), ('geld', 'Einstecken'), ('farbe', 'Sprühen'), ('unterhaltung', 'Zocken'), ('liebe', 'Verschenken')):
        if tag in t: return v
    return 'Werfen'
def verb_welt(t, d, name, w, h, rolle, sperr):
    """Was „Nutzen“ mit einem Ding macht, neben dem man steht."""
    if rolle: return ''
    if any(x.startswith('dienst-') for x in t) and max(w, h) > 70 and 'feind' not in t: return 'Ansprechen' if 'lebt' in t else 'Reingehen'
    if 'feind' in t: return ''
    if 'lebt' in t: return 'Quatschen' if 'mensch' in t else 'Streicheln' if 'tier' in t and 'reitbar' not in t else ''
    if t & {'fahrzeug', 'reitbar'}: return ''
    if 'schloss' in t: return 'Knacken'
    if 'weed' in t and 'pflanze' in t and d.startswith(('pflanze', 'baum')): return 'Ernten'
    if 'klo' in d: return 'Spülen'
    if name.startswith('Müll') and h > 60: return 'Wühlen'
    if 'musik' in t: return 'Aufdrehen'
    if max(w, h) < 90 and 'schwer' not in t: return ''
    if 'schlafplatz' in t: return 'Pennen'
    if t & {'essbar', 'trinkbar', 'alkohol', 'kalt'}: return 'Snacken'
    if t & {'spiel', 'unterhaltung'}: return 'Zocken'
    if 'sitz' in t and d.startswith('moebel'): return 'Chillen'
    return ''
def magazin(t, d, name):
    if 'schuss' not in t or 'waffe' not in t: return 0
    if 'knall' in t: return 3
    if 'salve' in t: return 100 if 'schwer' in t else 30
    if 'trommel' in d: return 6
    if 'zoom' in d: return 5
    if 'flint' in name.lower() or 'Abges' in name: return 4
    return 20 if t & {'heiss', 'wasser', 'weed'} else 12

class Aktionen:
    # ---------- Angriff ----------
    def frei(self, p): return not self.pause and not p.tut and not any(p.st.get(s, 0) > self.zeit for s in ('eis', 'schlaf'))
    def m_hau(self, p, m):
        z = self.zeit
        if not self.frei(p) or z < p.cd_hau: return
        ziel = None
        if 'x' in m:
            ziel = float(m['x']), float(m['y'])
            if not all(map(math.isfinite, ziel)): return
            p.f = 1 if ziel[0] >= p.x else -1
        e = self.dinge.get(p.hand); sitz = self.dinge.get(p.sitz)
        if not e and sitz and 'schuss' in sitz.tags: e = sitz
        if e and 'schuss' in e.tags: return self.abdruecken(p, e, ziel)
        art, n, weite, cd, stoss = self.waffenart(e)
        p.kombo = (p.kombo + 1) % 3 if z - p.hau_t < cd + .55 else 0; p.hau_t = z
        k = p.kombo if art != 'saege' else 0
        p.cd_hau = z + cd * (1.35 if k == 2 else 1); n *= (1.9 if k == 2 else 1) * (1.7 if p.st.get('stark', 0) > z else 1)
        self.ev.append(['hieb', p.name, art, k])
        vorn = [o for o in self.dinge.values() if o is not e and not o.halter and o.id != p.sitz and p.name not in o.sitze and not o.tags & {'crew', 'haus'} and (o.x - p.x) * p.f > -18 - o.w * .3 and self.dist(p, o) < weite - 40]
        lebend = sorted((o for o in vorn if o.tags & {'lebt', 'training'}), key=lambda o: self.dist(p, o))[:3 if art != 'faust' else 1]
        for o in lebend or sorted(vorn, key=lambda o: self.dist(p, o))[:1]:
            krit = random.random() < .12
            self.schaden(o, n * (1.7 if krit else random.uniform(.85, 1.15)), p.f * stoss * (2 if k == 2 else 1), p, krit)
            if e and o.id in self.dinge: self.waffeneffekt(o, e.tags)
        for q in self.leute.values():
            if q is not p and (q.x - p.x) * p.f > -15 and abs(q.x - p.x) < weite and abs(q.y - p.y) < 90:
                if self.pvp: self.schaden(q, n * .45, p.f * stoss, p)
                elif z > q.schutz: self.eins(q, t='stoss', vx=p.f * stoss * .8, vy=-120)      # Schubser ohne Schaden
    def waffenart(self, e):
        """(Animation, Schaden, Reichweite, Pause, Rückstoß)"""
        if not e: return 'faust', 11, 88, .27, 60
        t, d, n = e.tags, e.d, e.name
        if d.startswith('pistole.lang') and 'werkzeug' in t: return 'saege', 9, 130, .1, 40
        if 'messer' in d or 'waffe' in t and max(e.w, e.h) <= 56: return 'stich', 18, 100, .24, 50
        if t & {'waffe', 'werkzeug'}: return ('wucht', 42, 126, .62, 430) if 'schwer' in t or any(x in d + n for x in ('hammer', 'axt', 'keule', 'Hammer', 'Axt')) else ('hieb', 26, 134, .38, 230)
        return 'hieb', 11, 104, .36, 170
    def waffeneffekt(self, o, t):
        if 'heiss' in t: self.zuenden(o)
        for s in ('eis', 'gift', 'schlaf', 'liebe'):
            if s in t: self.status(o, s)
    def abdruecken(self, p, e, ziel):
        z = self.zeit; mag = magazin(e.tags, e.d, e.name)
        if e.lad > z: return
        if e.mag is None: e.mag = mag
        if mag and e.mag <= 0: return self.nachladen(p, e)
        schrot = mag == 4; p.cd_hau = z + (.09 if 'salve' in e.tags else 1. if 'zoom' in e.d and mag == 5 else .85 if 'knall' in e.tags else .7 if schrot else .2)
        if mag: e.mag -= 1; self.ev.append(['mag', e.id, e.mag])
        for i in range(5 if schrot else 1): self.schiessen(p, e, p.f, ziel, (i - 2) * .07 if schrot else random.uniform(-.02, .02), 13 if schrot else None, i)
        if mag and e.mag <= 0: self.nachladen(p, e)
    def nachladen(self, p, e):
        """Leeres Magazin lädt von allein nach."""
        mag = magazin(e.tags, e.d, e.name)
        if not mag or e.lad > self.zeit or e.mag in (None, mag): return False
        e.lad = self.zeit + 1.1; self.ev.append(['akt', p.name, 'Nachladen', 1.1, e.id]); return True
    def m_rolle(self, p, m):
        z = self.zeit
        if z < p.roll_cd or p.sitz or self.pause: return
        p.roll, p.roll_cd = z + .42, z + .85; self.ev.append(['rolle', p.name])
    def schiessen(self, von, e, f, ziel=None, streu=0., n=None, nr=0):
        t, sp = e.tags, ist_spieler(von); x0, y0 = von.x + f * min(40 + von.w * .2, 120), von.y - (52 if sp and not getattr(von, 'sitz', None) else von.h * .55)
        boese = 'feind' in von.tags; R = 900
        def egal(o):
            if o is von or o is e or 'haus' in o.tags or getattr(o, 'halter', None) or 'schwebt' in o.tags and 'lebt' not in o.tags: return True
            if ist_spieler(o): return 'waffe' in t and not self.pvp if sp else not boese or von.id == o.sitz
            if sp: return 'crew' in o.tags or o.id == von.sitz or von.name in o.sitze
            return not boese and 'feind' not in o.tags or boese and 'feind' in o.tags and 'lebt' in o.tags
        alle = [o for o in [*self.dinge.values(), *self.leute.values()] if not egal(o)]
        # Zielhilfe: lebende Gegner im Kegel vor der Waffe, Feinde zuerst. Mit der Maus zählt der Zeiger.
        if ziel is None:
            bester, wert = None, 1e9
            for o in alle:
                if not o.tags & {'lebt', 'training'}: continue
                dx, dy = (o.x - x0) * f, o.y - o.h * .55 - y0
                if 0 < dx < R and abs(dy) < dx * .9 + 40:
                    w = math.hypot(dx, dy) + (0 if 'feind' in o.tags else 500)
                    if w < wert: bester, wert = o, w
            if bester is not None: ziel = bester.x, bester.y - bester.h * .55
        winkel = math.atan2(ziel[1] - y0, abs(ziel[0] - x0) + 1) if ziel else 0.
        winkel += streu; ux, uy = f * math.cos(winkel), math.sin(winkel); treffer, dist = None, R
        for o in alle:
            a, b = 0., dist
            for s, u, lo, hi in ((x0, ux, o.x - o.w / 2 - 4, o.x + o.w / 2 + 4), (y0, uy, o.y - o.h - 6, o.y + 4)):
                if abs(u) < 1e-6:
                    if not lo <= s <= hi: b = -1
                else: c, d = sorted(((lo - s) / u, (hi - s) / u)); a, b = max(a, c), min(b, d)
            if a <= b and a < dist: treffer, dist = o, a
        if uy > .01 and treffer is None: dist = min(dist, max(0, (self.boden(x0, y0) - y0) / uy))
        x1, y1 = x0 + ux * dist, y0 + uy * dist; art = next((a for a in ART if a in t), 'kugel')
        self.ev.append(['schuss', round(x0), round(y0), round(x1), art, round(y1), von.name if sp else von.id, nr])
        if art == 'knall': return self.explosion(x1, y1, 150, von if sp else None)
        if treffer is None: return
        o = treffer; os = ist_spieler(o)
        if art == 'heiss': self.zuenden(o)
        elif art == 'wasser': self.loeschen(o)
        elif art == 'weed': self.wolke(o.x, o.y - o.h / 2, 150)
        elif art == 'beam':
            if os or not o.sperr: o.x = max(60, min(self.L['w'] - 60, o.x + f * 600)); o.y -= 200; os and self.eins(o, t='setz', x=o.x, y=o.y)
        elif art in ('schrumpf', 'wachs') and not os: self.groesse(o, .6 if art == 'schrumpf' else 1.5)
        elif art not in ('kugel', 'strom'): self.status(o, art)
        if 'waffe' in t:
            krit = sp and y1 < o.y - o.h * .72 and 'lebt' in o.tags                                  # Kopftreffer
            n = n or (9 if 'salve' in t else 85 if 'zoom' in e.d and 'salve' not in t else 24)
            self.schaden(o, 8 if os and not sp else n * .4 if os else n * (1.6 if krit else 1), f * (90 if 'salve' in t else 190), von if sp else None, krit)
    # ---------- Folgen von Treffern ----------
    def getroffen(self, o, von, stoss):
        """Ein Ding hat Schaden vom Spieler `von` bekommen: Unbeteiligte wehren sich oder rennen weg."""
        o.letzter = von.name
        if 'lebt' not in o.tags or 'feind' in o.tags or o.sperr: return
        o.opfer = True; o.tags.discard('treu')
        if o.tags & {'waffe', 'schuss', 'polizei', 'raub'} or random.random() < .3: o.tags.add('feind'); o.st.pop('angst', None); self.neu.add(o.id)
        else: o.st['angst'] = self.zeit + 7
    def umgehauen(self, o, stoss):
        self.ev.append(['umfall', round(o.x), round(o.y), o.d, o.c, o.w, o.h, 1 if stoss >= 0 else -1]); p = self.leute.get(o.letzter)
        if p:
            p.kos += 1; beute = random.randint(8, 25) + (60 if 'geld' in o.tags or 'geldgeil' in o.tags else 0) + (300 if 'stark' in o.tags and 'schwer' in o.tags else 0)
            if 'mensch' in o.tags: self.zahle(p, beute, o.x, o.y - o.h)
            if self.level is None and not self.welle and (o.opfer and 'mensch' in o.tags or 'polizei' in o.tags): self.fahnde(1)
        self.raus(o)
    def zahle(self, p, n, x=None, y=None):
        p.geld = max(0, p.geld + n); self.konto_neu = True; self.ev.append(['geld', round(p.x if x is None else x), round(p.y - 100 if y is None else y), n])
    # ---------- Benutzen ----------
    def m_nutz(self, p, m):
        if not self.frei(p) or self.zeit < p.cd: return
        e = self.dinge.get(p.hand)
        if e and not m.get('w'): return self.nutz_hand(p, e, m)
        z = self.dinge.get(m.get('id'))
        ok = lambda o: not o.halter and (o.verben()[1] or self.tragbar(p, o) or o.tags & {'fahrzeug', 'reitbar'} and not o.sperr and None in o.sitze)
        if not z or self.dist(p, z) > 130 or not ok(z): z = self.naechstes(p, 90, ok)
        if not z: return self.eins(p, t='nein', s='Hier gibt’s nichts zu nutzen. Tipp was ein!')
        if (v := z.verben()[1]): p.cd = self.zeit + .5; return self.nutz_welt(p, z, v)
        if z.tags & {'fahrzeug', 'reitbar'} and not z.sperr: return self.m_reit(p, {'id': z.id})
        self.m_nimm(p, {'id': z.id})
    def nutz_hand(self, p, e, m):
        v = e.verben()[0]; t = e.tags; z = self.zeit; p.cd = z + .4
        nah = self.naechstes(p, 95, lambda o: o is not e and 'lebt' in o.tags and not o.halter)
        if nah and nah.rolle and self.level is not None:                 # Mission: direkt abgeben
            vorher = list(self.ziele); self.pruefe_ziele(e)
            if self.ziele != vorher or e.id not in self.dinge: return
        if v in DAUER_TUN:
            d = DAUER_TUN[v]; p.tut = (z + d, v, e.id, nah.id if v == 'Heilen' and nah and 'feind' not in nah.tags and nah.hp < nah.mhp else None)
            self.ev.append(['akt', p.name, v, d, e.id]); return
        if v == 'Schießen': return self.abdruecken(p, e, None)
        if v == 'Zuschlagen': return self.m_hau(p, {})
        self.ev.append(['akt', p.name, v, .5, e.id])
        if v == 'Anrufen': return self.dienst_zeigen(p, e)
        if v == 'Zaubern':
            o = self.naechstes(p, 220, lambda o: o is not e and not o.sperr)
            if o: self.verwandle(o); self.ev.append(['zauber', round(o.x), round(o.y - o.h / 2)])
        elif v == 'Löschen':
            self.ev.append(['wasser', round(p.x + p.f * 60), round(p.y - 40)])
            for o in self.nahe(p.x + p.f * 60, p.y - 30, 130):
                if o is not e: self.loeschen(o)
            self.pruefe_ziele(e)
        elif v == 'Anzünden':
            o = self.naechstes(p, 130, lambda o: o is not e and o.tags & {'brennbar', 'weed', 'explosiv'})
            if o: self.zuenden(o); self.ev.append(['funke', round(o.x), round(o.y - o.h / 2)])
            self.pruefe_ziele(e)
        elif v == 'Knacken':
            o = self.naechstes(p, 120, lambda o: 'schloss' in o.tags)
            if o: self.knacken(p, o, 1)
            else: self.eins(p, t='nein', s='Dafür brauchst du einen Tresor.')
        elif v == 'Spielen':
            self.ev.append(['musik', round(p.x), round(p.y - 90)])
            for o in self.nahe(p.x, p.y, 380): self.status(o, 'tanz')
        elif v == 'Einstecken': n = kosten(t, e.d); self.raus(e); self.zahle(p, n)
        elif v == 'Sprühen':
            o = self.naechstes(p, 130, lambda o: o is not e and not o.halter)
            if o:
                c = o.c.split(); c[0] = random.choice(woerter.BUNT); o.c = ' '.join(c); self.neu.add(o.id); self.ev.append(['plopp', round(o.x), round(o.y - o.h / 2), max(o.w, o.h)])
        elif v == 'Zocken': p.hp = min(100, p.hp + 10); self.ev.append(['sag', p.name, random.choice(['Noch eine Runde!', 'Lag! Das war Lag!', 'Neuer Rekord!', 'Ez.'])])
        elif v == 'Verschenken':
            if nah: self.status(nah, 'liebe'); nah.tags.discard('feind'); self.raus(e, 'zauber')
            else: self.eins(p, t='nein', s='Stell dich zu jemandem, der Liebe braucht.')
        else: self.m_wirf(p, m)
    def tut_fertig(self, p):
        _, v, i, zid = p.tut; p.tut = None; e = self.dinge.get(i)
        if not e or p.hand != i: return
        o = self.dinge.get(zid) or p; t = e.tags
        if v == 'Rauchen':
            if 'weed' in t:
                for q in [o, *self.nahe(p.x + p.f * 60, p.y - 50, 70), *[q for q in self.leute.values() if abs(q.x - p.x) < 110 and abs(q.y - p.y) < 90]]: self.status(q, 'high')
            if 'liebe' in t: self.status(p, 'liebe')
            if 'schub' in t: self.status(p, 'schub')
            if t & {'zerbrechlich', 'schwer', 'metall', 'wasser', 'technik'} or e.d.startswith('joint.pfeife'): return          # Bong und Co. bleiben
            e.zuege = (4 if e.zuege is None else e.zuege) - 1
            if e.zuege <= 0: return self.raus(e, 'asche')
            if e.d.startswith('joint'): e.w = round(e.w * .84); self.neu.add(e.id)
            return
        if v == 'Anziehen':
            if 'schutz' in t: p.ruestung = 100; self.ev.append(['sag', p.name, 'Jetzt kann’s losgehen.'])
            elif 'tarnung' in t and self.hitze: self.hitze = max(0, self.hitze - 2); self.ev.append(['sag', p.name, 'Mich erkennt keiner.'])
            else: p.hp = min(100, p.hp + 15); self.ev.append(['sag', p.name, random.choice(['Steht mir, oder?', 'Drip ist gegeben.', 'Frisch aus der Kollektion.'])])
            return self.raus(e)
        self.wirkung(o, e); self.ev.append(['mampf', round(o.x + o.f * 8), round(o.y - o.h * .62)]); self.raus(e)
    def nutz_welt(self, p, e, v):
        z = self.zeit; self.ev.append(['akt', p.name, v, .6, e.id])
        if v in ('Ansprechen', 'Reingehen'): return self.dienst_zeigen(p, e)
        if v == 'Quatschen':
            e.f = 1 if p.x > e.x else -1; e.ziel = 0; e.plan = z + 3; self.sagt(e); return
        if v == 'Streicheln':
            self.status(e, 'liebe', 4); self.ev.append(['herz', round(e.x), round(e.y - e.h)])
            if random.random() < .4: e.tags.add('treu')
            return
        if v == 'Aufdrehen':
            self.ev.append(['musik', round(e.x), round(e.y - e.h)])
            for o in [*self.nahe(e.x, e.y, 420), *self.leute.values()]:
                if 'feind' not in o.tags and not ist_spieler(o): self.status(o, 'tanz')
            return
        if v in ('Chillen', 'Pennen'):
            if v == 'Pennen': self.status(p, 'schlaf')
            p.hp = min(100, p.hp + (100 if v == 'Pennen' else 35)); self.eins(p, t='setz', x=e.x, y=e.y - e.h * .45); return self.ev.append(['herz', round(e.x), round(e.y - e.h - 40)])
        if v == 'Spülen': return self.ev.append(['wasser', round(e.x), round(e.y - e.h * .6)])
        if v == 'Zocken': p.hp = min(100, p.hp + 10); return self.ev.append(['sag', p.name, random.choice(['Noch eine Runde!', 'Highscore!', 'Das Ding ist manipuliert!'])])
        if z < e.cd: return self.eins(p, t='nein', s={'Ernten': 'Die muss erst nachwachsen.', 'Snacken': 'Gerade leer. Gleich wieder.'}.get(v, 'Gerade nicht. Warte kurz.'))
        if v == 'Ernten':
            e.cd = z + 20
            for i in range(2 + (e.h > 150) * 2): self.gib(p, random.choice(['Knolle', 'Kush', 'Lila Haze', 'Amnesia Haze', 'White Widow']), i)
        elif v == 'Snacken': e.cd = z + 5; self.gib(p, random.choice(['Bier', 'Cola', 'Mate'] if e.tags & {'trinkbar', 'alkohol', 'kalt'} else ['Chips', 'Schokoriegel', 'Döner', 'Haschkeks']))
        elif v == 'Wühlen': e.cd = z + 8; self.gib(p, random.choice(['Pizza', 'Münze', 'Geld', 'Ratte', 'Joint', 'Glasflasche', 'Socke', 'Pistole', 'Schmerztabletten', 'Rolex', 'Bananenschale']))
        elif v == 'Knacken': self.knacken(p, e, .35)
    def knacken(self, p, o, chance):
        if random.random() > chance: o.cd = self.zeit + 2; self.fahnde(1); self.ev.append(['blitz', round(o.x), round(o.y - o.h), round(o.y - o.h - 200)]); return self.eins(p, t='nein', s='Alarm! Mit Dietrich oder Brechstange geht’s sicher.')
        self.raus(o, 'puff'); self.fahnde(2)
        for i in range(3): self.gib(p, 'Geldbündel' if i == 1 else 'Geld', i, o.x - 40 + i * 40, o.y - 60)
    def gib(self, p, wort, i=0, x=None, y=None):
        """Lässt ein Ding neben dem Spieler erscheinen."""
        r = woerter.verstehe(wort).get('dinge', []); e = None
        for b in r:
            if len(self.dinge) >= self.MAX: self.eins(p, t='nein', s='Die Welt ist voll. Lösch erst was!'); break
            x1 = p.x + p.f * (55 + b['w'] / 2 + i * 45) if x is None else x
            e = self.dazu(b, max(b['w'] / 2, min(self.L['w'] - b['w'] / 2, x1)), (min(p.y, self.boden(x1, p.y)) - 40) if y is None else y, p.name)
            self.ev.append(['plopp', round(e.x), round(e.y - e.h / 2), max(e.w, e.h)])
        return e
    # ---------- Dienstleistungen ----------
    def dienst_von(self, e): return next((x[7:] for x in e.tags if x.startswith('dienst-') and x[7:] in DIENSTE), None)
    def dienst_zeigen(self, p, e):
        k = self.dienst_von(e)
        if k: e.ziel = 0; e.plan = self.zeit + 8; g, a = DIENSTE[k]; self.eins(p, t='dienst', id=e.id, name=e.name, gruss=g, geld=p.geld, a=[[x[0], x[1]] for x in a])
    def m_dienst(self, p, m):
        e = self.dinge.get(m.get('id')); k = e and self.dienst_von(e); n = m.get('n')
        if not k or self.pause or not isinstance(n, int) or (e.halter != p.name and (e.halter or self.dist(p, e) > 260)) or not 0 <= n < len(DIENSTE[k][1]): return self.eins(p, t='dienstok', s='Zu weit weg.', geld=p.geld)
        if self.zeit < p.cd: return
        text, preis, wirkung = DIENSTE[k][1][n]; p.cd = self.zeit + .3
        if p.geld < preis: return self.eins(p, t='dienstok', s=f'Dafür fehlen dir {preis - p.geld} €. Geld gibt’s für Wellen, Ernte und Gerümpel.', geld=p.geld, fehl=1)
        if preis: self.zahle(p, -preis)
        s = ' '.join(x for x in [self.wirke_dienst(p, e, *w.partition(':')[::2], preis) for w in wirkung.split('|')] if x)
        self.eins(p, t='dienstok', s=s or 'Bitte sehr. Beehr uns bald wieder!', geld=p.geld)
    def wirke_dienst(self, p, e, art, w, preis):
        if art == 'ding':
            neu = [self.gib(p, x, i) for i, x in enumerate(w.split('+'))]
            if len(neu) == 1 and neu[0] and not p.hand and not p.sitz and self.tragbar(p, neu[0]): self.m_nimm(p, {'id': neu[0].id})
        elif art == 'wette':
            q, c = map(float, w.split(':'))
            if random.random() < c: g = round(preis * q); self.zahle(p, g); return f'Gewonnen! {g} € für dich.'
            return random.choice(['Leider nichts. Nächstes Mal!', 'Weg ist die Kohle.', 'Pech gehabt, Chef.'])
        elif art == 'crew':
            if sum('crew' in o.tags for o in self.dinge.values()) >= 5: self.zahle(p, preis); return 'Mehr als fünf Leute folgen euch nicht. Geld zurück.'
            for i, x in enumerate(w.split('+')):
                o = self.gib(p, x, i)
                if o: o.tags |= {'treu', 'crew'}; o.tags -= {t for t in o.tags if t.startswith('dienst-')}; o.hp = o.mhp = o.mhp * 2; self.neu.add(o.id)
            return 'Die gehören jetzt zu euch.'
        elif art == 'kauf':
            o = self.dinge.get(p.hand)
            if not o or o is e: return 'Nimm erst was in die Hand, das du loswerden willst.'
            n = kosten(o.tags, o.d); name = o.name; self.raus(o); self.zahle(p, n); return f'{name}? {n} € auf die Hand.'
        elif art == 'heil': p.hp = min(100, p.hp + int(w)); p.st.pop('gift', None); self.ev.append(['herz', round(p.x), round(p.y - 100)])
        elif art == 'st': self.status(p, w, 25)
        elif art == 'weste': p.ruestung = int(w)
        elif art == 'text': return w
        elif art == 'info': return random.choice(INFOS)
        elif art == 'sauber': self.hitze = 0; self.streife_weg(); return 'Akte? Welche Akte?'
        elif art == 'hitze':
            n = int(w)
            if n < 0: self.fahnde(-n)
            else: self.hitze = max(0, self.hitze - n); self.hitze or self.streife_weg()
        elif art == 'look': self.eins(p, t='look')
        elif art == 'zufall': o = self.gib(p, random.choice(woerter.ELEMENTE)['name']); return o and f'Drin war: {o.name}!'
        elif art == 'runde':
            for o in self.nahe(p.x, p.y, 600): 'feind' not in o.tags and self.status(o, 'tanz', 12)
            self.ev.append(['musik', round(p.x), round(p.y - 90)]); return 'Der ganze Laden liebt dich.'
        elif art == 'tuning':
            o = self.naechstes(p, 400, lambda o: 'fahrzeug' in o.tags)
            if not o: self.zahle(p, preis); return 'Kein Auto in der Nähe. Geld zurück.'
            o.tags.add('schnell'); c = o.c.split(); c[0] = random.choice(woerter.BUNT); o.c = ' '.join(c); self.neu.add(o.id); return f'{o.name} geht jetzt ab wie Rakete.'
        elif art == 'putzen':
            for o in self.nahe(p.x, p.y, 500):
                if 'stinkt' in o.tags or o.w * o.h < 1300 and not o.sperr: self.raus(o, 'puff')
        elif art == 'kredit':
            if self.level is not None: return 'Während einer Mission verleih ich nichts.'
            self.zahle(p, 300); p.schulden = self.zeit + 60; return 'Hier sind 300 €. In einer Minute schauen meine Jungs vorbei.'
        elif art == 'zensiert': self.ev.append(['zensiert', round(e.x), round(e.y - e.h * .45)]); p.hp = 100; self.status(p, 'liebe', 12); return 'Was im VIP-Zimmer passiert, bleibt im VIP-Zimmer.'
        elif art == 'wellen': return self.welle_an(p)
    # ---------- Wellen ----------
    def m_welle(self, p, m):
        if self.welle: self.welle_aus('Abgebrochen.')
        elif (s := self.welle_an(p)): self.eins(p, t='nein', s=s)
    def welle_an(self, p):
        if self.level is not None: return 'Wellen gibt’s nur im freien Spiel.'
        if self.welle: return 'Der Stress läuft schon!'
        self.welle = dict(n=0, bis=self.zeit + 3, leben=3 * len(self.leute), rest=0); self.hitze = 0; self.streife_weg(); self.ev.append(['welle', 0, 'Stress im Viertel!', 'Gleich kommen sie. Haut alle um, die euch blöd kommen.'])
        return 'Na dann: Fäuste hoch!'
    def welle_aus(self, s):
        n = self.welle['n']; self.welle = None
        for o in list(self.dinge.values()):
            if 'welle' in o.tags: self.raus(o, 'puff')
        if n > self.rekord: self.rekord = n; self.konto_neu = True; s += ' Neuer Rekord!'
        self.ev.append(['welle', n, f'Schluss bei Welle {n}', s])
    def welle_schritt(self):
        w = self.welle; feinde = sum('welle' in o.tags for o in self.dinge.values()); w['rest'] = feinde
        if w['bis']:
            if self.zeit < w['bis']: return
            w['bis'] = 0; w['n'] += 1; n = w['n']; wer = list(self.leute.values()); pool = WELLEN[min(len(WELLEN) - 1, (n - 1) // 2)]
            namen = [random.choice(pool) for _ in range(min(9, 1 + n + (len(wer) > 1)))] + (['Endboss'] if n % 5 == 0 else [])
            for i, s in enumerate(namen):
                if len(self.dinge) >= self.MAX:                                                         # Platz schaffen: unwichtiger Kleinkram zuerst
                    klein = [o for o in self.dinge.values() if not o.sperr and not o.halter and not any(o.sitze) and 'welle' not in o.tags]
                    if not klein: break
                    self.raus(min(klein, key=lambda o: o.w * o.h), 'puff')
                p = random.choice(wer); b = woerter.verstehe(s)['dinge'][0]; r = -1 if i % 2 else 1; x = p.x + r * random.randint(520, 760)
                if not 60 < x < self.L['w'] - 60 or self.boden(x, 500) > 700: x = p.x - r * random.randint(400, 640)
                x = max(60, min(self.L['w'] - 60, x)); x = 2250 if self.boden(x, 500) > 700 else x
                o = self.dazu(b, x, 560); o.tags |= {'feind', 'welle'}; o.tags -= {t for t in o.tags if t.startswith('dienst-')}; o.hp = o.mhp = o.mhp * (.7 + n * .09) * (4 if s == 'Endboss' else 1)
                self.ev.append(['puff', round(x), 520, 90])
            self.ev.append(['welle', n, f'Welle {n}', 'Achtung, der Endboss ist dabei!' if n % 5 == 0 else f'{len(namen)} Leute wollen Stress.'])
        elif not feinde:
            w['bis'] = self.zeit + 5; lohn = 40 + 20 * w['n']
            for p in self.leute.values(): p.hp = min(100, p.hp + 50); self.zahle(p, lohn)
            self.ev.append(['welle', w['n'], f'Welle {w["n"]} geschafft!', f'{lohn} € für jeden. Kurz durchatmen.'])
    # ---------- Fahndung ----------
    def fahnde(self, n):
        if self.level is None and not self.welle: self.hitze = min(5, self.hitze + n); self.hitze_t = self.zeit
    def streife_weg(self):
        for o in list(self.dinge.values()):
            if 'streife' in o.tags: self.raus(o, 'puff')
    def alltag(self):
        """Einmal pro Sekunde: Polizei, Kredit, Wellen, Kontostand."""
        z = self.zeit
        if self.welle: self.welle_schritt()
        if self.hitze and z - self.hitze_t > 25:
            self.hitze -= 1; self.hitze_t = z
            if not self.hitze: self.streife_weg()
        if self.level is None and len(self.dinge) < self.MAX - 2 and self.leute:
            streifen = sum('streife' in o.tags for o in self.dinge.values())
            if self.hitze and streifen < self.hitze and self.takt % 120 < 30: self.angreifer('Sondereinsatzkommando' if self.hitze > 3 else 'Polizist', 'streife', random.choice(list(self.leute.values())))
            for p in self.leute.values():
                if p.schulden and z > p.schulden: p.schulden = 0; [self.angreifer('Geldeintreiber', 'streife', p) for _ in range(2)]; self.eins(p, t='nein', s='Die Geldeintreiber sind da!')
        if self.konto_neu and self.takt % 150 == 0: self.konto_sichern()
    def angreifer(self, wort, tag, p):
        r = random.choice((-1, 1)); x = max(60, min(self.L['w'] - 60, p.x + r * 620)); x = p.x - r * 300 if self.boden(x, 500) > 700 else x
        o = self.dazu(woerter.verstehe(wort)['dinge'][0], x, 560); o.tags |= {'feind', tag}; o.tags -= {t for t in o.tags if t.startswith('dienst-')}
        self.ev.append(['puff', round(x), 520, 90])
    def konto_sichern(self):
        self.konto_neu = False
        for p in self.leute.values(): self.konto[p.name] = p.geld
        self.konto['rekord'] = self.rekord
        if self.konto_cb: self.konto_cb(dict(self.konto))
    # ---------- Menü ----------
    def m_pvp(self, p, m):
        if self.level is not None: return self.eins(p, t='nein', s='Duelle gibt’s nur im freien Spiel.')
        self.pvp = not self.pvp
        for q in self.leute.values(): q.punkte = 0
        self.ev.append(['info', 'Duell! Jetzt tut’s auch untereinander weh.' if self.pvp else 'Duell vorbei. Wieder Brüder.'])
    def m_viertel(self, p, m):
        if self.level is not None: return
        self.m_leeren(p, m); self.viertel()
    def viertel(self):
        for wort, x in VIERTEL:
            b = woerter.verstehe(wort)['dinge'][0]; self.dazu(b, x, 600)
    # ---------- Sprüche ----------
    def sagt(self, e):
        art = next((k for k in ('polizei', 'kifft', 'geldgeil') if k in e.tags), 'mensch')
        self.ev.append(['nsag', e.id, random.choice(SPRUECHE[art] if random.random() < .6 else SPRUECHE['mensch'])])
