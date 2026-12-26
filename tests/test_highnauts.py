"""python -m unittest discover tests  –  Wörter, Welt, alle Missionen, Konten."""
import os, random, sys, tempfile, unittest
from pathlib import Path
os.environ['DATA_DIR'] = tempfile.mkdtemp(); os.environ['COOKIE_SECURE'] = '0'
sys.path.insert(0, str(Path(__file__).parent.parent))
import app as server, spiel, woerter
from werkzeug.security import generate_password_hash

LOESUNG = {0: [('luis', 'Döner'), ('jimmy', 'Eistee')], 1: [('luis', 'Feuerzeug'), ('jimmy', 'Sofa')], 2: [('luis', 'Growlampe'), ('jimmy', 'Gießkanne')],
           3: [('luis', 'Geldkoffer'), ('jimmy', 'Goldkette')], 4: [('luis', 'Yacht'), ('jimmy', 'Bier')], 5: [('luis', 'Mikrofon'), ('jimmy', 'Schlagzeug')],
           6: [('luis', 'Kuchen'), ('jimmy', 'Pflaster')], 7: [('luis', 'Donut'), ('jimmy', 'Fußball')], 8: [('luis', 'Joint'), ('jimmy', 'Rakete')], 9: [('luis', 'Knolle'), ('jimmy', 'Lampe')]}

class Welt(unittest.TestCase):
    def setUp(self):
        random.seed(4); self.w = spiel.Welt(); self.w.rein('luis', {}); self.w.rein('jimmy', {})
    def lauf(self, s, w=None):
        for _ in range(int(s * 30)):
            (w or self.w).schritt()
            for p in (w or self.w).leute.values():
                while not p.aus.empty(): p.aus.get()
    def setz(self, wort, x, y=600, wer='luis'):
        e = self.w.dazu(woerter.verstehe(wort)['dinge'][0], x, y, wer); return e
    def test_feuer_und_wasser(self):
        b = self.setz('Holzhütte', 1000); self.setz('Feuer', 1000); self.lauf(4); self.assertIn('brennt', b.st)
        self.setz('Regenwolke', 1000, 300); self.lauf(2); self.assertNotIn('brennt', b.st)
    def test_bombe_explodiert(self):
        b = self.setz('Bombe', 1000); k = self.setz('Zombie', 1050); self.w.zuenden(b); self.lauf(3)
        self.assertNotIn(b.id, self.w.dinge); self.assertNotIn(k.id, self.w.dinge)
    def test_katze_jagt_maus(self):
        self.setz('Katze', 1000); m = self.setz('Maus', 1200); self.lauf(20); self.assertNotIn(m.id, self.w.dinge)
    def test_joint_macht_high(self):
        p = self.w.leute['luis']; e = self.setz('Joint', p.x); self.w.nachricht('luis', {'t': 'nimm', 'id': e.id}); self.w.zeit += 1
        self.w.nachricht('luis', {'t': 'nutz'}); self.lauf(3); self.assertIn('high', p.st)
    def nimm(self, wort, wer='luis'):
        p = self.w.leute[wer]; e = self.setz(wort, p.x, p.y, wer); self.w.zeit += 1; self.w.nachricht(wer, {'t': 'nimm', 'id': e.id}); self.assertEqual(p.hand, e.id, wort); self.w.zeit += 1; return e
    def test_schlagen_und_kombo(self):
        p = self.w.leute['luis']; p.x, p.f = 1000, 1; g = self.setz('Boxsack', 1060); n = []
        for _ in range(3): self.w.nachricht('luis', {'t': 'hau'}); n += [e[3] for e in self.w.ev if e[0] == 'treff']; self.lauf(.45)
        self.assertEqual(len(n), 3); self.assertGreater(n[2], n[0]); self.assertIn(g.id, self.w.dinge)
    def test_magazin_wird_leer_und_laedt_nach(self):
        self.w.leute['luis'].x = 1000; e = self.nimm('Pistole')
        for _ in range(12): self.w.nachricht('luis', {'t': 'hau'}); self.lauf(.25)
        self.assertEqual(e.mag, 0); self.lauf(1.3); self.assertEqual(e.mag, 12)
    def test_rolle_weicht_aus_und_duell_ist_aus(self):
        l, j = self.w.leute['luis'], self.w.leute['jimmy']; l.schutz = j.schutz = 0; l.x, j.x, l.f = 1000, 1040, 1
        self.w.nachricht('luis', {'t': 'hau'}); self.assertEqual(j.hp, 100); self.w.nachricht('luis', {'t': 'rolle'}); self.w.schaden(l, 50); self.assertEqual(l.hp, 100)
        self.w.nachricht('luis', {'t': 'pvp'}); self.w.zeit += 1; self.w.nachricht('luis', {'t': 'hau'}); self.assertLess(j.hp, 100)
    def test_wellen_kommen_und_enden(self):
        self.w.nachricht('luis', {'t': 'welle'}); self.lauf(4.5); self.assertEqual(self.w.welle['n'], 1); self.assertTrue([e for e in self.w.dinge.values() if 'welle' in e.tags])
        for e in list(self.w.dinge.values()): 'welle' in e.tags and self.w.schaden(e, 9999, 0, self.w.leute['luis'])
        self.lauf(7); self.assertEqual(self.w.welle['n'], 2); self.w.nachricht('luis', {'t': 'welle'}); self.assertIsNone(self.w.welle)
        self.assertFalse([e for e in self.w.dinge.values() if 'welle' in e.tags])
    def test_joint_hat_vier_zuege(self):
        e = self.nimm('Joint')
        for _ in range(4): self.assertIn(e.id, self.w.dinge); self.w.nachricht('luis', {'t': 'nutz'}); self.lauf(3)
        self.assertNotIn(e.id, self.w.dinge)
    def test_dienste(self):
        from dienste import DIENSTE
        angeboten = {t[7:] for d in woerter.ELEMENTE for t in d['tags'] if t.startswith('dienst-')}; self.assertEqual(angeboten, set(DIENSTE))
        for gruss, angebote in DIENSTE.values():
            for _, _, w in angebote:
                for x in w.split('|'):
                    for wort in x[5:].split('+') if x.startswith(('ding:', 'crew:')) else []: self.assertIn('dinge', woerter.verstehe(wort), wort)
        p = self.w.leute['luis']; p.geld = 5; d = self.setz('Dealer', p.x); self.w.nachricht('luis', {'t': 'dienst', 'id': d.id, 'n': 0}); self.assertEqual(p.geld, 5)
        p.geld = 50; self.w.zeit += 1; self.w.nachricht('luis', {'t': 'dienst', 'id': d.id, 'n': 0}); self.assertEqual(p.geld, 40); self.assertEqual(self.w.dinge[p.hand].name, 'Weedtüte')
    def test_unsinnige_nachrichten(self):
        for m in ({'t': 'hau', 'x': 'a', 'y': 1}, {'t': 'hau', 'x': 1}, {'t': 'dienst'}, {'t': 'dienst', 'id': 1, 'n': -1}, {'t': 'hau', 'x': float('nan'), 'y': 0}, {'t': 'nutz', 'id': 'x'}):
            try: self.w.nachricht('luis', m)
            except (TypeError, ValueError, KeyError): pass                        # fängt app.live genauso ab
        self.lauf(1)
    def test_leute_laufen_und_fallen_nicht_ins_wasser(self):
        m = [self.setz('Mann', 1500 + i * 90) for i in range(8)]; weg = 0
        for _ in range(900):
            vor = [e.x for e in m]; self.w.schritt(); weg += sum(abs(e.x - v) > .5 for e, v in zip(m, vor))
        self.assertGreater(weg / 7200, .45); self.assertTrue(all(e.x < 2320 for e in m))
    def test_adjektive(self):
        def eins(s): return woerter.verstehe(s)['dinge'][0]
        self.assertIn('boese', eins('großer böser Mann')['d']); self.assertEqual(eins('der Hund ist rot')['c'].split()[0], eins('roter Hund')['c'].split()[0])
        self.assertNotEqual(eins('dunkelroter Panzer')['c'], eins('roter Panzer')['c']); self.assertGreater(eins('größter Hund')['w'], eins('Hund')['w']); self.assertIn('zrost', eins('rostiges Auto')['d'])
        for a in 'traurig glücklich arm sexy hässlich rostig gestreift treu feige mutig illegal kugelsicher verletzt krank tätowiert bärtig kiffend stockbesoffen'.split(): self.assertTrue(woerter.adjektiv(woerter.norm(a)), a)
    def test_schwarzes_loch_schluckt(self):
        self.setz('Schwarzes Loch', 1000, 560); a = self.setz('Apfel', 1120); self.lauf(6); self.assertNotIn(a.id, self.w.dinge)
    def test_volle_welt_bleibt_schnell(self):
        import time
        while len(self.w.dinge) < spiel.MAX_DINGE: self.w.dazu(dict(random.choice(woerter.ELEMENTE)), random.randint(100, 3500), 300, 'luis')
        t = time.perf_counter(); self.lauf(10); self.assertLess((time.perf_counter() - t) / 300, .012)
    def test_alles_laeuft_ohne_fehler(self):
        for i in range(0, len(woerter.ELEMENTE), 60):
            self.w.m_leeren(None, {})
            for d in woerter.ELEMENTE[i:i + 60]: self.w.dazu(dict(d), random.randint(100, 3500), 400, 'luis')
            self.lauf(5)
            for n in ('luis', 'jimmy'):
                for e in list(self.w.dinge.values())[:12]:
                    self.w.leute[n].x, self.w.leute[n].y = e.x, e.y; self.w.zeit += 1
                    for t in ('nimm', 'nutz', 'wirf', 'reit', 'absteig'): self.w.nachricht(n, {'t': t})
    def test_alle_missionen_loesbar(self):
        for nr in range(10):
            w = self.w; w.lade_level(nr); L = w.L; self.lauf(1)
            for p in w.leute.values(): p.schutz = 1e9; p.x = 100
            for z in L['ziele']:
                if z['typ'] != 'gib' or z['w'] is None: continue
                wer = spiel.SPIELER[z['w']]; wort = dict(LOESUNG[nr])[wer]; r = next(e for e in w.dinge.values() if e.rolle == z['rolle'])
                falsch = 'jimmy' if wer == 'luis' else 'luis'; i = L['ziele'].index(z)
                x = self.setz(wort, r.x + r.w / 2, r.y - 5, falsch); self.lauf(.3); self.assertFalse(w.ziele[i], (nr, 'falscher Spieler zählt nicht')); w.raus(x)
                self.setz(wort, r.x + r.w / 2, r.y - 5, wer); self.lauf(.5); self.assertTrue(w.ziele[i], (nr, z['t']))
            if nr == 2:
                for e in list(w.dinge.values()): e.rolle == 'schaedling' and w.schaden(e, 999)
            if nr == 4:
                for p in w.leute.values(): p.x, p.y = 1700, 600
            if nr == 5: [self.setz('Partygast', 1300 + i * 60) for i in range(3)]
            if nr == 6: [self.setz('Regenwolke', x, 250) for x in (1080, 1330, 1490)]
            if nr == 7: self.setz('Zelt', 1000)
            if nr == 8: w.wirkung(next(e for e in w.dinge.values() if e.rolle == 'hund'), self.setz('Schlaftrank', 500))
            if nr == 9: w.wolke(*[(e.x, e.y - 60) for e in w.dinge.values() if e.rolle == 'drache'][0], 300)
            self.lauf(2.5); self.assertTrue(all(w.ziele), (nr, w.ziele)); self.assertFalse(w.fertig)
            w.leute['luis'].x, w.leute['luis'].y = w.nug.x, 600; self.lauf(.5); self.assertFalse(w.fertig, 'einer allein reicht nicht')
            w.leute['jimmy'].x, w.leute['jimmy'].y = w.nug.x, 600; self.lauf(.5); self.assertTrue(w.fertig); self.assertIn(nr, w.geschafft)
    def test_mission_nur_zu_zweit(self):
        self.w.nachricht('luis', {'t': 'wahl', 'n': 0}); self.assertIsNone(self.w.level); self.w.nachricht('jimmy', {'t': 'wahl', 'n': 0}); self.assertEqual(self.w.level, 0)
        z = self.w.zeit; self.w.geht('jimmy', self.w.leute['jimmy'].aus); self.assertTrue(self.w.pause); self.lauf(1); self.assertEqual(self.w.zeit, z)
        v = spiel.Welt(); v.rein('luis', {}); v.nachricht('luis', {'t': 'wahl', 'n': 0}); self.assertIsNone(v.level)

class Woerter(unittest.TestCase):
    def name(self, s): return [(d['basis'], len(woerter.verstehe(s)['dinge'])) for d in woerter.verstehe(s)['dinge']][0]
    def test_grammatik(self):
        for s, b, n in (('drei brennende Hunde', 'Hund', 3), ('Bäume', 'Baum', 1), ('ein riesiger Hanfpanzer', 'Panzer', 1), ('schwarzes loch', 'Schwarzes Loch', 1), ('Bier und Döner', 'Bier', 2)): self.assertEqual(self.name(s), (b, n), s)
    def test_grenzen(self):
        self.assertEqual(self.name('Dildo')[0], 'Zensurbalken'); self.assertIn('fehler', woerter.verstehe('Kind')); self.assertIn('Hund', woerter.verstehe('Hunt')['vorschlaege'])
    def test_umfang(self): self.assertGreater(len(woerter.ELEMENTE), 1000)

class Konten(unittest.TestCase):
    def setUp(self):
        with server.db() as c:
            c.execute('DELETE FROM users'); c.execute('DELETE FROM attempts')
            for n in ('luis', 'jimmy'): c.execute('INSERT INTO users(name,password) VALUES(?,?)', (n, generate_password_hash('geheim-geheim')))
        self.c = server.app.test_client()
    def post(self, u, d, m='post'):
        t = self.c.get('/api/session').json['csrf']; return getattr(self.c, m)(u, json=d, headers={'X-CSRF-Token': t})
    def rein(self, n='luis'): return self.post('/api/login', {'name': n, 'password': 'geheim-geheim'})
    def test_ablauf(self):
        self.assertEqual(self.c.get('/api/ich').status_code, 401); self.assertEqual(self.c.get('/static/spiel.js').status_code, 401)
        self.assertEqual(self.c.post('/api/login', json={}).status_code, 403); self.assertEqual(self.rein().status_code, 200)
        self.assertEqual(self.c.get('/api/ich').json['name'], 'luis')
        self.assertEqual(self.post('/api/aussehen', {'haar': '#ff0000', 'frisur': 'afro', 'bart': '<b>'}, 'put').json['frisur'], 'afro')
        a = self.c.get('/api/ich').json['aussehen']; self.assertEqual((a['haar'], a['bart']), ('#ff0000', 'schnurr'))
        with server.db() as c: self.assertNotIn('geheim', c.execute('SELECT password FROM users').fetchone()[0])
    def test_limit(self):
        for _ in range(10): self.assertEqual(self.post('/api/login', {'name': 'luis', 'password': 'x'}).status_code, 401)
        self.assertEqual(self.rein().status_code, 429); self.assertEqual(self.rein('jimmy').status_code, 200)
    def test_passwortwechsel_meldet_andere_ab(self):
        self.rein(); b, self.c = self.c, server.app.test_client(); self.rein()
        self.assertEqual(self.post('/api/passwort', {'alt': 'falsch', 'neu': 'neues-passwort'}, 'patch').status_code, 403)
        self.assertEqual(self.post('/api/passwort', {'alt': 'geheim-geheim', 'neu': 'neues-passwort'}, 'patch').status_code, 200)
        self.assertEqual(self.c.get('/api/ich').status_code, 200); self.assertEqual(b.get('/api/ich').status_code, 401)
    def test_basteln(self):
        self.rein(); d = dict(name='Quasselwumms', vorlage='Hund', farben=['#112233'], groesse=2, tags=['weed', 'quatsch'])
        self.assertEqual(self.post('/api/basteln', d).status_code, 200); e = woerter.verstehe('fliegender Quasselwumms')['dinge'][0]; self.assertIn('weed', e['tags']); self.assertNotIn('quatsch', e['tags'])
        self.assertEqual(self.post('/api/basteln', {**d, 'name': 'Hund'}).status_code, 409); self.assertEqual(self.post('/api/basteln', {**d, 'name': 'Kind'}).status_code, 400)

if __name__ == '__main__': unittest.main()
