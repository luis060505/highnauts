"""Highnauts-Welt: kleine 2D-Simulation, in der Dinge über Eigenschaften aufeinander reagieren.
Der Server rechnet alles außer der eigenen Spielfigur; die bewegt jeder Client selbst (keine Verzögerung)."""
import json, math, queue, random, threading, time
import woerter
from aktionen import Aktionen, magazin, verb_hand, verb_welt
from missionen import MISSIONEN, SANDBOX

TAKT, SENDE = 1 / 30, 2          # 30 Schritte/s, jeder zweite wird verschickt
MAX_DINGE = 80                   # hält Speicher und Rechenzeit klein
SPIELER = ('luis', 'jimmy')
STATUS = ['brennt', 'eis', 'high', 'schlaf', 'tanz', 'nass', 'liebe', 'voll', 'trip', 'gift', 'schub', 'schrumpf', 'wachs', 'stark', 'angst']
DAUER = dict(brennt=9, eis=4, high=22, schlaf=9, tanz=6, nass=5, liebe=12, voll=16, trip=16, gift=6, schub=12, schrumpf=14, wachs=14, stark=16, angst=10)
RUHE = ('eis', 'high', 'schlaf', 'tanz', 'liebe')

class Ding:
    __slots__ = ('id', 'name', 'd', 'c', 'w', 'h', 'x', 'y', 'vx', 'vy', 'tags', 'hp', 'mhp', 'st', 'f', 'halter', 'sitze', 'zieh', 'zieh_t',
                 'von', 'rolle', 'sperr', 'sagt', 'ziel', 'steht', 'lunte', 'cd', 'alt', 'ox', 'oy', 't0', 'dank',
                 'mag', 'lad', 'ang', 'letzter', 'opfer', 'wurf', 'zuege', 'plan')
    def __init__(s, i, b, x, y, von=None):
        s.id, s.name, s.d, s.c, s.w, s.h = i, b['name'], b['d'], b['c'], b['w'], b['h']
        s.x, s.y, s.vx, s.vy, s.tags, s.von = x, y, 0., 0., set(b['tags']), von
        s.mhp = s.hp = max(18, math.sqrt(s.w * s.h) * .8) * (2 if 'schwer' in s.tags else 1) * b.get('hp', 1)
        s.st, s.f, s.halter, s.sitze, s.zieh, s.zieh_t = {}, 1, None, [None, None], None, 0
        s.rolle = s.sagt = None; s.sperr = s.steht = s.dank = False
        s.ziel, s.lunte, s.cd, s.alt, s.ox, s.oy, s.t0 = 0., 0., 0., None, x, y, 0.
        s.mag = s.ang = s.letzter = s.wurf = s.zuege = None; s.lad = s.plan = 0.; s.opfer = False
    def verben(s): return verb_hand(s.tags, s.d), verb_welt(s.tags, s.d, s.name, s.w, s.h, s.rolle, s.sperr)
    def info(s):
        return dict(i=s.id, n=s.name, d=s.d, c=s.c, w=s.w, h=s.h, x=round(s.x), y=round(s.y), f=s.f, g=' '.join(sorted(s.tags)),
                    sp=int(s.sperr), sg=s.sagt, ha=s.halter, si=s.sitze, r=s.rolle or '', v=s.verben(), mg=magazin(s.tags, s.d, s.name), m=s.mag)

class Spieler:
    w, h = 40, 92
    def __init__(s, name, aussehen):
        s.name, s.aussehen = name, aussehen
        s.x = s.y = 0.; s.f, s.a, s.hp, s.hand, s.sitz = 1, 0, 100, None, None
        s.st, s.tags, s.aus, s.cd, s.schutz, s.alt_st = {}, {'lebt', 'mensch', 'spieler'}, None, 0, 0, None
        s.geld, s.ruestung, s.kos, s.punkte, s.schulden = 100, 0, 0, 0, 0
        s.tut, s.cd_hau, s.hau_t, s.kombo, s.roll, s.roll_cd = None, 0., -9., 0, 0., 0.
    @property
    def id(s): return s.name

class Welt(Aktionen):
    MAX = MAX_DINGE
    def __init__(self, lade=None, speichere=None, sieg=None, entdeckt=None, konto=None, konto_cb=None, viertel=False):
        self.lock = threading.RLock()
        self.leute = {}; self.speichere, self.sieg_cb, self.entdeckt = speichere, sieg, entdeckt
        self.wahl, self.geschafft, self.zeit, self.takt = {}, set(), 0., 0
        self.konto, self.konto_cb, self.konto_neu = dict(konto or {}), konto_cb, False; self.rekord = self.konto.get('rekord', 0)
        self.gespeichert = lade; self.schmutz = False
        self.lade_level(None); self._stop = False
        if viertel and not self.dinge: self.viertel()                                  # direkt was los statt leerer Wiese
    # ---------- Aufbau ----------
    def lade_level(self, nr):
        if getattr(self, 'level', 0) is None and hasattr(self, 'dinge'): self.sichern()
        self.level = nr; self.L = SANDBOX if nr is None else MISSIONEN[nr]
        self.dinge, self.naechste, self.ev, self.neu, self.weg = {}, 1, [], set(), set()
        self.ziele = [False] * len(self.L['ziele']); self.nug = None; self.fertig = False; self.wahl = {}
        self.welle, self.hitze, self.hitze_t, self.pvp, self.stand_alt = None, 0, 0., False, None
        for n, p in self.leute.items(): self._start(p)
        if nr is None:
            for e in self.gespeichert or []:
                try: self.dazu(dict(e, tags=set(e['tags'])), e['x'], e['y'])
                except (KeyError, TypeError): pass
        else:
            for wort, x, o in self.L['dinge']:
                b = woerter.verstehe(wort)['dinge'][0]
                b['w'] = round(b['w'] * o.get('gross', 1)); b['h'] = round(b['h'] * o.get('gross', 1))
                e = self.dazu(b, x, o.get('y', 600))
                e.rolle, e.sagt, e.sperr = o.get('rolle'), o.get('sagt'), bool(o.get('sperr') or o.get('rolle'))
                e.name = o.get('name', e.name)
                if 'hp' in o: e.hp = e.mhp = o['hp']
                if 'st' in o: e.st[o['st']] = 1e9
        self.voll_senden()
    def _start(self, p):
        i = SPIELER.index(p.name) if p.name in SPIELER else 0
        p.x, p.y = self.L['start'][i], 600; p.hp, p.hand, p.sitz, p.st, p.schutz = 100, None, None, {}, self.zeit + 3; p.tut = None; p.schulden = 0; p.cd = p.cd_hau = p.roll = p.roll_cd = 0.
    def dazu(self, b, x, y, von=None):
        e = Ding(self.naechste, b, x, y, von); self.naechste += 1; e.t0 = self.zeit
        for s in b.get('st', []) if isinstance(b.get('st'), list) else []: e.st[s] = self.zeit + (1e9 if s in ('brennt', 'high', 'voll', 'trip') else DAUER.get(s, 8))
        self.dinge[e.id] = e; self.neu.add(e.id); self.schmutz = True
        return e
    def raus(self, e, art=None):
        if self.dinge.pop(e.id, None) is None: return
        if art: self.ev.append([art, round(e.x), round(e.y - e.h / 2), max(e.w, e.h)])
        for p in self.leute.values():
            if p.hand == e.id: p.hand = None
            if p.sitz == e.id: p.sitz = None
        self.weg.add(e.id); self.neu.discard(e.id); self.schmutz = True
    def sichern(self):
        if self.level is not None or not self.schmutz: return
        self.gespeichert = [dict(name=e.name, d=e.d, c=e.c, w=e.w, h=e.h, x=round(e.x), y=round(e.y), tags=sorted(e.tags)) for e in self.dinge.values() if not e.tags & {'streife', 'welle'}]
        self.schmutz = False
        if self.speichere: self.speichere(self.gespeichert)
    # ---------- Verbindung ----------
    def rein(self, name, aussehen):
        with self.lock:
            alt = self.leute.get(name)
            if alt and alt.aus: alt.aus.put(None)
            p = alt or Spieler(name, aussehen); p.aussehen = aussehen
            neu = not alt; p.aus = queue.Queue(400); self.leute[name] = p
            if neu: p.geld = self.konto.get(name, 100); self._start(p)
            self.voll_senden(); return p, p.aus
    def geht(self, name, aus):
        with self.lock:
            p = self.leute.get(name)
            if not p or p.aus is not aus: return
            for e in self.dinge.values():
                if e.halter == name: e.halter = None; self.neu.add(e.id)
                if name in e.sitze: e.sitze[e.sitze.index(name)] = None; self.neu.add(e.id)
                if e.zieh == name: e.zieh = None
            self.konto_sichern(); del self.leute[name]; self.wahl.pop(name, None); self.ev.append(['info', f'{name.capitalize()} ist raus.'])
            if not self.leute: self.sichern()
            self.voll_senden()
    def _an(self, p, m):
        try: p.aus.put_nowait(m)
        except queue.Full:                      # Leitung hängt: trennen, der Client verbindet sich neu
            with p.aus.mutex: p.aus.queue.clear()
            p.aus.put_nowait(None)
    def alle(self, d):
        m = json.dumps(d, separators=(',', ':'), ensure_ascii=False)
        for p in self.leute.values(): self._an(p, m)
    def eins(self, p, **d): self._an(p, json.dumps(d, separators=(',', ':'), ensure_ascii=False))
    def voll_senden(self):
        L = self.L; self.neu.clear(); self.weg.clear()
        for e in self.dinge.values(): e.alt = None
        self.stand_alt = None
        for p in self.leute.values(): p.alt_st = None
        self.alle(dict(t='welt', level=self.level, name=L['name'], text=L['text'], himmel=L['himmel'], w=L['w'], grund=L['grund'], wasser=L.get('wasser', []),
                       ziele=[dict(t=z['t'], w=z['w'], ok=o) for z, o in zip(L['ziele'], self.ziele)], dinge=[e.info() for e in self.dinge.values()],
                       leute=[dict(n=p.name, x=p.x, y=p.y, a=p.aussehen) for p in self.leute.values()], pause=self.pause, wahl=self.wahl,
                       geschafft=sorted(self.geschafft), fertig=self.fertig))
    @property
    def pause(self): return self.level is not None and len(self.leute) < 2
    # ---------- Nachrichten ----------
    def nachricht(self, name, m):
        with self.lock:
            p = self.leute.get(name); f = getattr(self, 'm_' + str(m.get('t')), None)
            if p and f: f(p, m)
    def m_p(self, p, m):
        x, y = float(m['x']), float(m['y'])
        if not (math.isfinite(x) and math.isfinite(y)): return
        p.x = max(0, min(self.L['w'], x)); p.y = max(-900, min(1200, y)); p.f = 1 if m.get('f', 1) > 0 else -1; p.a = int(m.get('a', 0)) & 7
    def m_ping(self, p, m): self.eins(p, t='pong')
    def m_wort(self, p, m):
        if self.pause: return self.eins(p, t='nein', s='Erst wenn ihr beide da seid!')
        r = woerter.verstehe(m.get('s', ''))
        if 'dinge' not in r: return self.eins(p, t='nein', s=r.get('fehler'), u=r.get('unbekannt'), v=r.get('vorschlaege', []))
        for i, b in enumerate(r['dinge']):
            if len(self.dinge) >= MAX_DINGE: self.eins(p, t='nein', s=f'Die Welt ist voll (max. {MAX_DINGE} Dinge). Lösch erst was!'); break
            x = p.x + p.f * (60 + b['w'] / 2 + i * min(130, b['w'] * .8)); x = max(b['w'] / 2, min(self.L['w'] - b['w'] / 2, x))
            y = min(p.y, self.boden(x, p.y)) - (30 if 'schwebt' not in b['tags'] and 'fliegt' not in b['tags'] else 190)
            e = self.dazu(b, x, y, p.name); e.f = p.f; self.ev.append(['plopp', round(x), round(y - b['h'] / 2), max(b['w'], b['h'])])
            if self.entdeckt: self.entdeckt(p.name, b.get('basis', b['name']))
        if r.get('ignoriert'): self.eins(p, t='nein', s='Nicht verstanden: ' + ', '.join(r['ignoriert']) + '. Rest ist da!')
    def m_nimm(self, p, m):
        e = self.dinge.get(m.get('id')) or self.naechstes(p, 90, lambda e: self.tragbar(p, e))
        if p.tut: return
        if p.hand: return self.m_ab(p, m)
        if not e or not self.tragbar(p, e) or self.dist(p, e) > 170: return self.eins(p, t='nein', s='Zu groß, zu schwer oder zu weit weg.' if e else 'Hier ist nichts zum Nehmen.')
        e.halter, e.zieh, p.hand = p.name, None, e.id; self.neu.add(e.id)
    def tragbar(self, p, e): return not e.sperr and not e.halter and not any(e.sitze) and (max(e.w, e.h) <= 135 and 'schwer' not in e.tags or 'stark' in p.st)
    def m_ab(self, p, m, vx=0, vy=0):
        e = self.dinge.get(p.hand); p.hand = None
        if e: e.halter = None; e.x, e.y = p.x + p.f * 34, p.y - 24; e.vx, e.vy = vx, vy; self.neu.add(e.id)
        return e
    def m_wirf(self, p, m):
        if p.hand:
            e = self.m_ab(p, m, p.f * 760, -300); e.von = p.name; e.wurf = (p.name, self.zeit + 1.6); p.tut = None; self.ev.append(['akt', p.name, 'Werfen', .3, e.id])
            if 'explosiv' in e.tags: e.lunte = 1.3
    def m_zieh(self, p, m):
        e = self.dinge.get(m.get('id'))
        if not e or e.sperr or e.halter or any(e.sitze) or (e.zieh and e.zieh != p.name) or self.pause: return
        x, y = float(m['x']), float(m['y'])
        if not (math.isfinite(x) and math.isfinite(y)): return
        e.vx, e.vy = max(-700, min(700, (x - e.x) * 6)), max(-700, min(700, (y - e.y) * 6))
        e.zieh, e.zieh_t = p.name, self.zeit; e.von = p.name if e.von is None else e.von
        e.x, e.y = max(0, min(self.L['w'], x)), max(-800, min(860, y))
        if not self.L.get('wasser') : e.y = min(e.y, self.boden(e.x, e.y))
    def m_los(self, p, m):
        for e in self.dinge.values():
            if e.zieh == p.name: e.zieh = None; e.ox, e.oy = e.x, e.y
    def m_weg(self, p, m):
        e = self.dinge.get(m.get('id'))
        if e and not e.sperr: self.raus(e, 'puff')
    def m_leeren(self, p, m):
        for e in list(self.dinge.values()):
            if not e.sperr: self.raus(e, 'puff')
    def m_reit(self, p, m):
        if p.sitz: return self.m_absteig(p, m)
        e = self.dinge.get(m.get('id')) or self.naechstes(p, 150, lambda e: e.tags & {'fahrzeug', 'reitbar'} and not e.sperr)
        if not e or e.sperr or e.halter or not e.tags & {'fahrzeug', 'reitbar'} or None not in e.sitze or self.dist(p, e) > 260: return self.eins(p, t='nein', s='Hier ist nichts zum Fahren oder Reiten.')
        e.sitze[e.sitze.index(None)] = p.name; e.zieh = None; p.sitz = e.id; self.neu.add(e.id)
        if e.sitze[0] == p.name: self.eins(p, t='setz', x=e.x, y=e.y)
    def m_absteig(self, p, m):
        e = self.dinge.get(p.sitz); p.sitz = None
        if e and p.name in e.sitze:
            e.sitze[e.sitze.index(p.name)] = None
            if e.sitze[0] is None and e.sitze[1]: e.sitze.reverse()
            e.ox, e.oy = e.x, e.y; self.neu.add(e.id); self.eins(p, t='setz', x=e.x, y=e.y - e.h * .5)
    def m_sag(self, p, m):
        s = str(m.get('s', '')).strip()[:90]
        if s: self.ev.append(['sag', p.name, s])
    def m_wahl(self, p, m):
        n = m.get('n')
        if n is not None and not (isinstance(n, int) and 0 <= n < len(MISSIONEN)): return
        if n is None: self.lade_level(None); return
        if len(self.leute) < 2: return self.eins(p, t='nein', s='Missionen gehen nur, wenn ihr beide online seid.')
        self.wahl[p.name] = n
        if len(self.wahl) == 2 and len(set(self.wahl.values())) == 1: self.lade_level(n)
        else: self.alle(dict(t='wahl', wahl=self.wahl))
    def m_nichtwahl(self, p, m): self.wahl.clear(); self.alle(dict(t='wahl', wahl={}))
    def m_tipp(self, p, m): self.eins(p, t='nein', s='💡 ' + self.L['tipp'])
    # ---------- Wirkungen ----------
    def status(self, o, s, dauer=None):
        if s == 'schlaf' or s == 'eis':
            if isinstance(o, Spieler): dauer = 2.5
        if 'lebt' not in o.tags and s not in ('brennt', 'nass', 'eis'): return
        o.st[s] = max(o.st.get(s, 0), self.zeit + (dauer or DAUER.get(s, 8)))
        if s == 'eis': o.st.pop('brennt', None)
    def wirkung(self, o, e):
        t = e.tags; sp = isinstance(o, Spieler)
        for tag, s in (('weed', 'high'), ('alkohol', 'voll'), ('rausch', 'voll'), ('trip', 'trip'), ('schub', 'schub'), ('liebe', 'liebe'), ('schlaf', 'schlaf'), ('tanz', 'tanz'), ('gift', 'gift'), ('stark', 'stark')):
            if tag in t: self.status(o, s)
        if 'scharf' in t: self.zuenden(o) if not sp else self.status(o, 'brennt', 2)
        if 'schrumpf' in t: self.status(o, 'schrumpf') if sp else self.groesse(o, .6)
        if 'wachs' in t: self.status(o, 'wachs') if sp else self.groesse(o, 1.5)
        if t & {'essbar', 'trinkbar', 'heilt'} and 'gift' not in t:
            o.hp = min(100 if sp else o.mhp, o.hp + (100 if 'heilt' in t else 25))
            if 'heilt' in t: o.st.pop('gift', None)
        if 'essbar' in t and 'weed' not in t: o.st.pop('high', None) if o.st.get('high', 0) < 1e8 else None
        if not sp and 'feind' in o.tags and t & {'essbar', 'liebe'} and 'gift' not in t and not o.sperr and random.random() < .5: o.tags.discard('feind'); o.tags.add('treu'); self.neu.add(o.id)
    def groesse(self, o, k):
        if not 12 < max(o.w, o.h) * k < 700: return
        o.w, o.h = round(o.w * k), round(o.h * k); self.neu.add(o.id)
    def verwandle(self, o):
        b = dict(random.choice(woerter.ELEMENTE)); self.raus(o, 'zauber'); return self.dazu(b, o.x, o.y, o.von)
    def zuenden(self, o):
        if 'wasser' in o.tags or o.st.get('nass', 0) > self.zeit: return
        if 'explosiv' in o.tags: o.lunte = o.lunte or 1.2
        if o.st.get('eis', 0) > self.zeit: o.st.pop('eis'); return
        if o.tags & {'brennbar', 'lebt', 'weed'} and 'heiss' not in o.tags: o.st['brennt'] = max(o.st.get('brennt', 0), self.zeit + (3 if isinstance(o, Spieler) else 1e9 if getattr(o, 'sperr', 0) else 9))
    def loeschen(self, o):
        war = o.st.pop('brennt', None); o.st['nass'] = self.zeit + 5
        if war: self.ev.append(['zisch', round(o.x), round(o.y - o.h / 2)])
        if not isinstance(o, Spieler):
            o.lunte = 0
            if 'heiss' in o.tags and 'wetter.feuer' in o.d: self.raus(o, 'zisch')
    def wolke(self, x, y, r, ausser=None):
        self.ev.append(['wolke', round(x), round(y), r])
        for o in [*self.nahe(x, y, r + 40), *[p for p in self.leute.values() if math.hypot(p.x - x, p.y - 50 - y) < r]]: self.status(o, 'high')
    def schaden(self, o, n, stoss=0, von=None, krit=False):
        if isinstance(o, Spieler):
            if self.zeit < o.schutz: return
            if self.zeit < o.roll: return self.ev.append(['daneben', o.name])
            if o.ruestung > 0: ab = min(o.ruestung, n * .75); o.ruestung -= ab; n -= ab
            o.hp -= n; self.ev.append(['aua', o.name, round(n)])
            if stoss: self.eins(o, t='stoss', vx=stoss, vy=-180)
            if o.hp <= 0: self.ko(o, von)
            return
        if o.sperr and 'feind' not in o.tags and o.rolle != 'schaedling': return
        if 'schutz' in o.tags: n *= .5
        if n >= 2: self.ev.append(['treff', round(o.x), round(o.y - o.h * .7), round(n), int(krit), o.id])
        if von: self.getroffen(o, von, stoss)
        if 'haus' not in o.tags and not any(o.sitze): o.vx += stoss * (.25 if 'schwer' in o.tags else 1); o.vy -= abs(stoss) * (.5 if 'schwer' not in o.tags else .1)
        if o.ang and n > 15: o.ang = None                                              # harte Treffer unterbrechen den Angriff
        if 'training' in o.tags: return
        o.hp -= n
        if 'explosiv' in o.tags and n > 5: o.lunte = o.lunte or .1
        if o.hp <= 0: self.umgehauen(o, stoss) if 'lebt' in o.tags else self.raus(o, 'klirr' if 'zerbrechlich' in o.tags else 'puff')
    def ko(self, o, von=None):
        self.ev.append(['ko', o.name]); self.m_ab(o, {}); self.m_absteig(o, {}) if o.sitz else None
        if von and von is not o: von.punkte += 1
        if self.level is None and not self.pvp and o.geld > 20: self.zahle(o, -(o.geld // 10))
        o.hp, o.st, o.schutz, o.tut, o.ruestung = 100, {}, self.zeit + 3, None, 0
        if self.welle:
            self.welle['leben'] -= 1
            if self.welle['leben'] <= 0: self.welle_aus('Alle Leben weg.')
            o.y -= 60
        else: self.hitze = 0; self.streife_weg(); o.x, o.y = self.L['start'][SPIELER.index(o.name) if o.name in SPIELER else 0], 600
        self.eins(o, t='setz', x=o.x, y=o.y - 60)
    def explosion(self, x, y, r, von=None):
        self.ev.append(['bumm', round(x), round(y), r])
        for o in list(self.dinge.values()):
            d = math.hypot(o.x - x, o.y - o.h / 2 - y) - min(o.w, o.h) / 2
            if d < r and o.id in self.dinge:
                self.schaden(o, 110 * (1 - max(0, d) / r) + 8, (1 if o.x > x else -1) * 420, von)
                if o.id in self.dinge: self.zuenden(o)
        for p in self.leute.values():
            d = math.hypot(p.x - x, p.y - 45 - y)
            if d < r: self.schaden(p, 60 * (1 - d / r), (1 if p.x > x else -1) * 700)
    # ---------- Hilfen ----------
    @staticmethod
    def dist(a, b): return math.hypot(max(0, abs(a.x - b.x) - b.w / 2), max(0, abs((a.y - a.h / 2) - (b.y - b.h / 2)) - b.h / 2))
    def nahe(self, x, y, r): return [o for o in list(self.dinge.values()) if not o.halter and math.hypot(max(0, abs(o.x - x) - o.w / 2), max(0, abs(o.y - o.h / 2 - y) - o.h / 2)) < r]
    def naechstes(self, p, r, ok):
        k = [(self.dist(p, o), o.id, o) for o in self.dinge.values() if ok(o)]; k = [x for x in k if x[0] < r]
        return min(k)[2] if k else None
    def boden(self, x, y):
        g = [t[1] for t in self.L['grund'] if t[0] <= x <= t[0] + t[2] and t[1] >= y - 40]
        return min(g) if g else 2000
    def im_wasser(self, x, y):
        for a, b, w, h in self.L.get('wasser', []):
            if a <= x <= a + w and b <= y <= b + h + 30: return b
        return None
    # ---------- Schritt ----------
    def schritt(self, dt=TAKT):
        self.takt += 1
        if self.pause: return self.senden()
        self.zeit += dt; ds = list(self.dinge.values())
        platten = [o for o in ds if 'fest' in o.tags and not o.halter and not o.zieh]
        for e in ds:
            if e.id not in self.dinge: continue
            if e.halter:
                p = self.leute[e.halter]; e.x, e.y, e.f = p.x + p.f * 24, p.y - 26, p.f
            elif e.sitze[0]:
                p = self.leute[e.sitze[0]]; e.vx = e.vx * .8 + (p.x - e.x) / dt * .2; e.x, e.y, e.f = p.x, p.y, p.f
                if abs(e.vx) > 230 and 'fahrzeug' in e.tags and self.zeit > e.cd: self.ueberfahren(e, p)
                if e.sitze[1]: q = self.leute[e.sitze[1]]; q.x, q.y = e.x, e.y
            elif e.zieh:
                if self.zeit - e.zieh_t > 6: e.zieh = None
            else:
                if e.ang and self.zeit >= e.ang[0]: self.zuschlagen(e)
                if e.id not in self.dinge: continue
                if 'lebt' in e.tags and (self.takt + e.id) % 8 == 0: self.denken(e, ds)
                self.bewegen(e, dt, platten)
                if e.wurf: self.wurf_trifft(e)
            if e.lunte:
                e.lunte -= dt
                if e.lunte <= 0: self.raus(e); self.explosion(e.x, e.y - e.h / 2, 480 if 'mega' in e.tags else 170, self.leute.get(e.von) if e.wurf else None); 'weed' in e.tags and self.wolke(e.x, e.y - 40, 320); continue
            if e.y > 1000:
                if e.sperr: e.x, e.y, e.vy = e.ox, 500, 0
                else: self.raus(e)
        if self.takt % 5 == 0: self.reagieren(list(self.dinge.values()), dt * 5)
        if self.takt % 6 == 0 and self.level is not None: self.pruefe_ziele(); self.pruefe_nug()
        if self.takt % 30 == 0: self.alltag()
        for p in list(self.leute.values()):
            if p.tut and self.zeit >= p.tut[0]: self.tut_fertig(p)
            if (e := self.dinge.get(p.hand)) and e.lad and self.zeit >= e.lad: e.lad = 0.; e.mag = magazin(e.tags, e.d, e.name); self.ev.append(['mag', e.id, e.mag])
            if p.st.get('gift', 0) > self.zeit or p.st.get('brennt', 0) > self.zeit:
                p.hp -= 5 * dt
                if p.hp <= 0: self.schaden(p, 1)
            elif p.hp < 100: p.hp = min(100, p.hp + 2.5 * dt)
        if self.level is None and self.takt % 1800 == 0: self.sichern()
        self.senden()
    def bewegen(self, e, dt, platten):
        t, z = e.tags, self.zeit; lebt = 'lebt' in t; still = e.st.get('eis', 0) > z or e.st.get('schlaf', 0) > z
        if 'schwebt' in t: e.x += e.vx * dt; e.vx *= .92; e.y += math.sin(z * 1.4 + e.id) * .12; e.vy = 0; return
        ob = self.im_wasser(e.x, e.y - e.h * .3); fliegt = 'fliegt' in t and not still
        if fliegt:
            if lebt: hoehe = min(self.boden(e.x, e.y), 600) - 170 - (e.id % 5) * 28; e.vy += ((hoehe - e.y) * 1.6 - e.vy) * dt * 2 + math.sin(z * 3 + e.id) * 4
            else: e.vy = math.sin(z * 2 + e.id) * 14
        elif ob is not None and t & {'schwimmt', 'boot', 'lebt', 'wassertier'}:
            if 'wassertier' in t: e.vy += (math.sin(z + e.id) * 26 - e.vy) * dt * 3; e.vy = max(e.vy, 20) if e.y - e.h < ob else e.vy
            else: e.vy += ((ob + e.h * (.25 if 'boot' in t else .4) - e.y) * 5 - e.vy) * min(1, dt * 5)
        else: e.vy = min(950, e.vy + (1500 if ob is None else 260) * dt); e.vy = min(e.vy, 130) if 'schirm' in t else e.vy
        if ob is not None and not lebt: e.vx *= .95
        if lebt and not still:
            v = e.ziel * (.45 if e.st.get('high', 0) > z else 1)
            if 'wassertier' in t and ob is None and not fliegt: v = 0
            e.vx += (v - e.vx) * min(1, dt * 5)
            if abs(e.vx) > 8 and not e.ang and abs(e.vx) < 240: e.f = 1 if e.vx > 0 else -1
        elif e.steht: e.vx *= .82 if 'schwer' in t or e.w > 60 else .93
        e.steht = False; nx, ny = e.x + e.vx * dt, e.y + e.vy * dt; hb = e.w / 2
        for a, b, w, h in self.L['grund']:
            if a < nx + hb and nx - hb < a + w:
                mitte = a - hb * .0 <= nx <= a + w
                if e.y <= b + 14 and ny >= b and (mitte or e.w > 90): ny = b; self.landen(e)
                elif mitte and e.y > b + 14 and e.y - e.h < b + h and not e.steht and not (a - 2 < e.x < a + w + 2): nx = e.x; e.vx *= -.3; e.ziel *= -1
        if e.vy >= 0 and not e.steht and not fliegt:
            for o in platten:
                if o is e or o.w * 1.2 < e.w or o.d.startswith(e.d) and o.id > e.id: continue
                top = o.y - o.h + (o.h * .5 if 'bruecke' in o.d else 0)
                if abs(e.x - o.x) < o.w / 2 and e.y <= top + 10 and ny >= top: ny = top; self.landen(e); break
        if ny > 860 and self.boden(nx, 800) > 1500 and ny < 0: ny = 860
        e.x = max(min(hb, self.L['w'] / 2), min(max(self.L['w'] - hb, self.L['w'] / 2), nx)); e.y = ny
        if e.x != nx: e.vx *= -.5; e.ziel *= -1
    def landen(self, e):
        v = e.vy; e.steht = True; e.vy = 0
        if v > 330 and 'explosiv' in e.tags and ('wurf' in e.tags or v > 800): e.lunte = e.lunte or .05
        if v > 420 and 'zerbrechlich' in e.tags and not e.sperr: self.raus(e, 'klirr')
        elif v > 140 and 'feder' in e.tags: e.vy = -v * .68; e.steht = False
        if v > 330 and 'wurf' in e.tags and 'gift' in e.tags and e.id in self.dinge: [self.status(o, 'gift') for o in self.nahe(e.x, e.y, 130) if o is not e]; self.raus(e, 'puff')
    def denken(self, e, ds):
        z, t = self.zeit, e.tags
        if any(e.st.get(s, 0) > z for s in ('eis', 'schlaf')): e.ziel = 0; return
        if e.ang: e.ziel = 0; return
        if e.st.get('tanz', 0) > z: e.ziel = 40 * math.sin(z * 6); return
        tempo = (170 if 'schnell' in t else 35 if 'langsam' in t else 85) * (1.7 if e.st.get('schub', 0) > z else 1)
        ruhig = any(e.st.get(s, 0) > z for s in RUHE); jagd = bool(t & {'welle', 'streife'}); bestes, d0, mode = None, 4000 if jagd else 460, 0
        if e.st.get('angst', 0) > z and not e.sperr and self.leute:
            p = min(self.leute.values(), key=lambda p: abs(p.x - e.x)); e.ziel = (1 if e.x >= p.x else -1) * tempo * 2.1; return
        def nah(o, m, bonus=0):
            nonlocal bestes, d0, mode
            d = abs(o.x - e.x) + abs(o.y - e.y) * .5 - bonus
            if d < d0: bestes, d0, mode = o, d, m
        for o in ds:
            if o is e or o.halter or o.id not in self.dinge or jagd and 'crew' not in o.tags: continue
            if 'lebt' in o.tags:
                if t & {'beute'} and o.tags & {'raub'} or 'mensch' in t and not t & {'waffe', 'feind', 'schuss'} and 'gruselig' in o.tags and 'feind' in o.tags:
                    if abs(o.x - e.x) < 260: nah(o, -1, 200)
                elif not ruhig and 'raub' in t and 'beute' in o.tags and not o.sperr: nah(o, 2)
                elif not ruhig and 'feind' in t and 'feind' not in o.tags and 'fliegt' not in o.tags: nah(o, 2)
                elif not ruhig and ('crew' in t and 'waffe' in t or t & {'polizei', 'waffe'} and 'mensch' in t and 'feind' not in t) and 'feind' in o.tags: nah(o, 2)
            elif not e.sperr and ('abschreck' in o.tags and 'fliegt' in t): nah(o, -1, 200)
            elif not e.sperr and not o.sperr and (('essbar' in o.tags and not ('vegetarier' in t and 'fleisch' in o.tags) and o.w < 120 and (z - o.t0 > 4)) or 'geldgeil' in t and 'geld' in o.tags or 'kifft' in t and 'weed' in o.tags and o.w < 110 or 'saeuft' in t and 'alkohol' in o.tags): nah(o, 1)
        for p in self.leute.values():
            if 'feind' in t and not ruhig and z > p.schutz: nah(p, 2)
            elif 'treu' in t and abs(p.x - e.x) > 90: nah(p, 3, -60)
        if e.sperr and e.rolle and 'feind' not in t: e.ziel = 0; return
        if not bestes: return self.schlendern(e, tempo)
        r = 1 if bestes.x > e.x else -1; nahgenug = abs(bestes.x - e.x) < (e.w + bestes.w) / 2 + 8 and abs((bestes.y - bestes.h / 2) - (e.y - e.h / 2)) < (e.h + bestes.h) / 2 + (90 if 'fliegt' in t else 10)
        if mode == -1: e.ziel = -r * tempo * 1.6; return
        e.ziel = 0 if nahgenug else r * tempo * (1.35 if mode == 2 else 1)
        if e.rolle == 'drache': e.ziel *= .5
        if mode == 2:
            dx, dy = abs(bestes.x - e.x), abs(bestes.y - e.y); e.f = r
            art = 'schuss' if 'schuss' in t and dx < 520 and dy < 220 else 'atem' if 'heiss' in t and dx < 230 and e.h > 60 else 'hau' if nahgenug else None
            if art == 'schuss' and dx < 380: e.ziel = 0 if dx > 150 else -r * tempo * .6        # Schützen halten Abstand
            if art and z > e.cd: e.ang = (z + (.55 if art == 'schuss' else .42), art, bestes); e.ziel = 0; self.ev.append(['warn', e.id, art])
        elif mode == 1 and nahgenug:
            self.wirkung(e, bestes); self.ev.append(['npuste', e.id] if 'weed' in bestes.tags else ['mampf', round(e.x), round(e.y - e.h * .7)]); self.raus(bestes)
    def schlendern(self, e, tempo):
        """Leute und Tiere sind unterwegs: laufen ein Stück, bleiben kurz stehen, quatschen, kiffen."""
        z, t = self.zeit, e.tags
        if e.sperr: e.ziel = 0; return
        if e.ziel and not t & {'fliegt', 'schwimmt'} and self.boden(e.x + math.copysign(70, e.ziel), e.y) > e.y + 150: e.ziel = -e.ziel; e.plan = z + 2; return
        if z < e.plan: return
        if e.ziel and random.random() < (.1 if 'unruhig' in t else .4):
            e.ziel = 0; e.plan = z + random.uniform(.8, 2.4)
            if 'kifft' in t and random.random() < .5: self.ev.append(['npuste', e.id]); e.plan += 1.5
            elif 'mensch' in t and random.random() < .3: self.sagt(e)
            elif 'laut' in t or 'musik' in t and random.random() < .3: self.ev.append(['musik', round(e.x), round(e.y - e.h)])
            return
        rand = 260 if self.L['w'] > 900 else 60; hin = 1 if e.x < rand else -1 if e.x > self.L['w'] - rand else random.choice((-1, 1))
        if self.boden(e.x + hin * 200, e.y) > e.y + 150 and not t & {'fliegt', 'schwimmt'}: hin = -hin      # nicht ins Wasser laufen
        e.ziel = hin * tempo * random.uniform(.6, 1); e.plan = z + random.uniform(1.6, 5)
    def zuschlagen(self, e):
        """Der angekündigte Angriff kommt. Wer rechtzeitig wegrollt oder weggeht, wird nicht getroffen."""
        _, art, o = e.ang; e.ang = None; z, t = self.zeit, e.tags; sp = isinstance(o, Spieler)
        e.cd = z + (1.7 if art == 'schuss' else 2. if art == 'atem' else .9) * random.uniform(.8, 1.3)
        if any(e.st.get(s, 0) > z for s in RUHE) or (o.name not in self.leute if sp else o.id not in self.dinge): return
        r = 1 if o.x > e.x else -1; e.f = r
        if art == 'schuss': return self.schiessen(e, e, r, (o.x, o.y - o.h * .5), random.uniform(-.07, .07))
        if art == 'atem':
            self.ev.append(['atem', round(e.x + r * e.w * .45), round(e.y - e.h * .5), r])
            if abs(o.x - e.x) < 280 and (not sp or z > o.roll): self.zuenden(o); self.schaden(o, 9, r * 200)
            for q in self.nahe(e.x + r * 170, e.y - 30, 120): q is not e and self.zuenden(q)
            return
        self.ev.append(['nhieb', e.id, r])
        if abs(o.x - e.x) > (e.w + o.w) / 2 + 34 or abs((o.y - o.h / 2) - (e.y - e.h / 2)) > (e.h + o.h) / 2 + (90 if 'fliegt' in t else 20): return
        if sp and z < o.roll: return self.ev.append(['daneben', o.name])
        self.schaden(o, 22 if 'schwer' in t else 14 if 'waffe' in t else 10, r * (420 if 'schwer' in t else 240))
        if not sp and o.hp > 0 and 'infiziert' in t and 'mensch' in o.tags and not o.sperr and o.id in self.dinge:
            x, y = o.x, o.y; self.raus(o, 'puff'); self.dazu(woerter.verstehe('Zombie')['dinge'][0], x, y)
        elif 'eis' in t: self.status(o, 'eis')
        elif 'gift' in t: self.status(o, 'gift')
    def ueberfahren(self, e, p):
        for o in self.nahe(e.x, e.y - e.h * .4, e.w * .4):
            if o is not e and 'lebt' in o.tags and not o.tags & {'crew', 'fliegt', 'reitbar'} and not o.sperr: e.cd = self.zeit + .25; self.schaden(o, abs(e.vx) * .13, math.copysign(480, e.vx), p)
    def wurf_trifft(self, e):
        name, bis = e.wurf; p = self.leute.get(name)
        if self.zeit > bis or abs(e.vx) + abs(e.vy) < 200 or not p: e.wurf = None if self.zeit > bis else e.wurf; return
        for o in self.nahe(e.x, e.y - e.h / 2, 12 + min(e.w, e.h) / 2):
            if o is e or not o.tags & {'lebt', 'training'} or 'crew' in o.tags or o.id not in self.dinge: continue
            e.wurf = None; r = math.copysign(1, e.vx)
            self.schaden(o, 14 + min(40, math.sqrt(e.w * e.h) * .3) * (1.6 if 'waffe' in e.tags else 1), r * 260, p); e.vx *= -.25
            if 'explosiv' in e.tags: e.wurf = (name, bis); e.lunte = .02
            if 'zerbrechlich' in e.tags: self.raus(e, 'klirr')
            break
    def reagieren(self, ds, dt):
        z = self.zeit
        for e in ds:
            if e.id not in self.dinge: continue
            for s in [s for s, b in e.st.items() if b < z]: del e.st[s]
            t = e.tags; brennt = 'brennt' in e.st; heiss = brennt or 'heiss' in t
            if brennt and not e.sperr:
                e.hp -= dt * (7 if 'lebt' in t else 9)
                if 'weed' in t and random.random() < dt * .9: self.wolke(e.x, e.y - e.h, 150 + e.w * .6)
                if 'explosiv' in t: e.lunte = e.lunte or 1.2
                if e.hp <= 0: self.raus(e, 'asche'); continue
            elif brennt and 'weed' in t and random.random() < dt * .8: self.wolke(e.x, e.y - e.h, 200)
            if e.halter and not brennt: continue
            aktiv = heiss or t & {'wasser', 'eis', 'loch', 'magnet', 'portal', 'strom', 'gift', 'musik', 'tanz', 'gefahr', 'stachel', 'sog', 'regen', 'heilt', 'wind', 'druck', 'liebe', 'rauch', 'schlaf', 'lichtscheu'}
            if not aktiv: continue
            weit = 330 if t & {'loch', 'magnet', 'sog'} else 300 if t & {'musik', 'tanz'} and 'lebt' not in t else 0
            for o in ds + list(self.leute.values()):
                if o is e or (not isinstance(o, Spieler) and (o.id not in self.dinge or o.halter)): continue
                sp = isinstance(o, Spieler); dx, dy = o.x - e.x, (o.y - o.h / 2) - (e.y - e.h / 2)
                nah = abs(dx) < (e.w + o.w) / 2 + 6 and abs(dy) < (e.h + o.h) / 2 + 6
                if weit and math.hypot(dx, dy) < weit + e.w / 2:
                    if t & {'loch', 'sog', 'magnet'} and not sp and not o.sperr and ('magnet' not in t or 'metall' in o.tags) and not o.zieh and not any(o.sitze):
                        k = 260 / max(60, math.hypot(dx, dy)); o.vx -= dx * k * dt * 6; o.vy -= dy * k * dt * 6 + 40; o.x -= dx * k * dt * .25; o.y -= dy * k * dt * .25
                        if 'loch' in t and math.hypot(dx, dy) < e.w * .5: self.raus(o, 'schluck'); continue
                    if t & {'musik', 'tanz'} and 'lebt' in o.tags and 'lebt' not in t and not sp and 'feind' not in o.tags and random.random() < .06: self.status(o, 'tanz', 2.5)
                if 'regen' in t and abs(dx) < e.w / 2 + 20 and 0 < dy < 700:
                    if not sp or 'brennt' in o.st: self.loeschen(o) if 'brennt' in o.st or getattr(o, 'd', '').startswith('wetter.feuer') else o.st.__setitem__('nass', z + 2)
                    if 'strom' in t and random.random() < dt * .25: self.ev.append(['blitz', round(o.x), round(o.y - o.h), round(e.y)]); self.schaden(o, 24); o.id in self.dinge and self.zuenden(o)
                if not nah: continue
                if heiss and random.random() < dt * (3 if brennt else 2.2) and not (sp and 'lebt' in t):
                    if o.tags & {'brennbar', 'explosiv'} or 'weed' in o.tags or ('lebt' in o.tags and not brennt and 'lebt' not in t and 'lampe' not in e.d): self.zuenden(o)
                    if 'eis' in o.tags and not sp and 'lebt' not in o.tags and not o.sperr: self.raus(o, 'zisch'); continue
                if 'wasser' in t and 'lebt' not in t and ('brennt' in o.st or not sp and 'wetter.feuer' in o.d): self.loeschen(o)
                if 'eis' in t and 'lebt' in o.tags and 'eis' not in o.tags and not sp and 'lebt' not in t and random.random() < dt * .5: self.status(o, 'eis')
                if t & {'gefahr', 'stachel'} and 'lebt' in o.tags and 'lebt' not in t and random.random() < dt * 1.2: self.schaden(o, 10, 200 if dx > 0 else -200)
                if 'strom' in t and 'wasser' in o.tags and 'lebt' in o.tags and random.random() < dt: self.schaden(o, 14)
                if 'druck' in t and 'lebt' in o.tags and z - e.t0 > 2: e.lunte = e.lunte or .05
                if 'gift' in t and 'lebt' in o.tags and 'gift' not in o.tags and 'lebt' not in t and random.random() < dt * .5: self.status(o, 'gift')
                if 'heilt' in t and 'lebt' in o.tags and 'feind' not in o.tags: o.hp = min(100 if sp else o.mhp, o.hp + 12 * dt)
                if 'liebe' in t and 'lebt' in o.tags and not sp and random.random() < dt * .5: self.status(o, 'liebe')
                if 'schlaf' in t and 'lebt' in o.tags and not sp and 'lebt' not in t: self.status(o, 'schlaf')
                if 'rauch' in t and 'weed' in t and 'schwebt' in t and 'lebt' in o.tags: self.status(o, 'high')
                if 'wind' in t and not sp and not o.sperr and 'schwer' not in o.tags: o.vx += (90 if dx > 0 else -90); o.vy -= 60
                if 'lebt' in o.tags and 'vampirschutz' in t and 'lichtscheu' in o.tags: self.schaden(o, 30)
                if 'lichtscheu' in t and not sp and o.tags & {'vampirschutz'} | ({'x'} if 'wetter.sonne' in o.d else set()): self.zuenden(e); self.schaden(e, 12)
                if 'portal' in t and z > e.cd:
                    aus = [q for q in ds if q is not e and 'portal' in q.tags and q.id in self.dinge]
                    if aus and 'portal' not in o.tags and (sp and not o.sitz or not sp and not o.sperr):
                        q = random.choice(aus); q.cd = e.cd = z + 1.5; o.x, o.y = q.x, q.y - 4; self.ev.append(['zauber', round(q.x), round(q.y - q.h / 2)]); sp and self.eins(o, t='setz', x=o.x, y=o.y)
            if 'gift' in e.st and 'lebt' in t and not e.sperr: self.schaden(e, 5 * dt) if e.hp > 5 * dt else self.raus(e, 'puff')
        for p in self.leute.values():
            for s in [s for s, b in p.st.items() if b < z]: del p.st[s]
    # ---------- Ziele ----------
    def pruefe_ziele(self, nur=None):
        if self.level is None or self.fertig: return
        for i, g in enumerate(self.L['ziele']):
            if self.ziele[i] or not self.erfuellt(g, nur): continue
            self.ziele[i] = True; self.ev.append(['ziel', i])
            if all(self.ziele): 
                x, y = self.L['nug']; b = dict(name='Goldenes Nug', d='nug', c='#ffcf3a', w=70, h=84, tags={'schwebt', 'licht'})
                self.nug = self.dazu(b, x, y); self.nug.sperr = True; self.nug.rolle = 'nug'; self.ev.append(['nug', x, y])
    def erfuellt(self, g, nur):
        rollen = [e for e in self.dinge.values() if g.get('rolle') and e.rolle == g['rolle']]; z = self.zeit
        wer = None if g['w'] is None else SPIELER[g['w']]; typ = g['typ']
        if typ == 'gib' and rollen:
            r = rollen[0]; tags, ohne, und = set(g['tags'].split()), set(g.get('ohne', '').split()), set(g.get('und', '').split())
            for e in ([nur] if nur else list(self.dinge.values())):
                if e.sperr or e.von is None or (wer and e.von != wer) or not e.tags & tags or e.tags & ohne or (und and not e.tags & und) or max(e.w, e.h) < g.get('min', 0): continue
                if abs(e.x - r.x) > (e.w + r.w) / 2 + (110 if nur else 45) or abs((e.y - e.h / 2) - (r.y - r.h / 2)) > (e.h + r.h) / 2 + (330 if e.tags & {'schwebt', 'regen', 'fliegt'} else 50): continue
                if e.zieh and g.get('weg'): e.zieh = None
                if g.get('wirkt'): r.st[g['wirkt']] = 1e9
                if g.get('weg'): self.wirkung(r, e); self.ev.append(['mampf', round(r.x), round(r.y - r.h * .7)]); self.raus(e)
                r.sagt = random.choice(['Ehrenmann!', 'Genau das! Danke, Bruder!', 'Jawoll, so läuft das!', 'Stabil!']); self.neu.add(r.id); return True
            return False
        if typ == 'weg': return not rollen
        if typ == 'ruhe': return all(any(e.st.get(s, 0) > z for s in RUHE) or 'feind' not in e.tags for e in rollen)
        if typ == 'aus': return not any('brennt' in e.st for e in rollen)
        if typ == 'drueben': return len(self.leute) == 2 and all(p.x > g['x'] and p.y <= 620 for p in self.leute.values())
        if typ == 'zahl': return sum(1 for e in self.dinge.values() if e.von and e.tags & set(g['tags'].split())) >= g['n']
        return False
    def pruefe_nug(self):
        n = self.nug
        if not n or self.fertig or len(self.leute) < 2: return
        if all(abs(p.x - n.x) < 130 and abs(p.y - n.y) < 260 for p in self.leute.values()):
            self.fertig = True; self.geschafft.add(self.level); self.ev.append(['sieg', self.level]); self.raus(n, 'zauber')
            if self.sieg_cb: self.sieg_cb(self.level)
    # ---------- Versand: nur Änderungen ----------
    def senden(self):
        if self.takt % SENDE or not self.leute: return
        z, d = self.zeit, []
        for e in self.dinge.values():
            bits = sum(1 << i for i, s in enumerate(STATUS) if e.st.get(s, 0) > z)
            k = (round(e.x), round(e.y), e.f, bits, max(0, round(e.hp / e.mhp * 20)))
            if k != e.alt: e.alt = k; d.append([e.id, *k])
        for p in self.leute.values():
            bits = sum(1 << i for i, s in enumerate(STATUS) if p.st.get(s, 0) > z); k = (bits, round(p.hp))
            if k != p.alt_st: p.alt_st = k; self.ev.append(['st', p.name, *k])
        st = (self.hitze, self.pvp, self.rekord, self.welle and (self.welle['n'], self.welle['rest'], max(0, self.welle['leben']), round(max(0, self.welle['bis'] - z))), {p.name: (p.geld, round(p.ruestung), p.punkte) for p in self.leute.values()})
        if st != self.stand_alt: self.stand_alt = st; self.ev.append(['stand', dict(zip(('hitze', 'pvp', 'rekord', 'welle', 'leute'), st))])
        m = dict(t='s', p=[[p.name, round(p.x, 1), round(p.y, 1), p.f, p.a] for p in self.leute.values()])
        if d: m['d'] = d
        if self.neu: m['neu'] = [self.dinge[i].info() for i in self.neu if i in self.dinge]
        if self.weg: m['weg'] = list(self.weg)
        if self.ev: m['e'] = self.ev
        self.neu, self.weg, self.ev = set(), set(), []
        self.alle(m)
    def laufen(self):
        naechst = time.monotonic()
        while not self._stop:
            with self.lock:
                if self.leute:
                    try: self.schritt()
                    except Exception:
                        import traceback; traceback.print_exc()
            naechst += TAKT if self.leute else .2
            pause = naechst - time.monotonic()
            if pause > 0: time.sleep(pause)
            else: naechst = time.monotonic()
