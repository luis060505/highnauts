"""Dienstleistungen im Viertel. Jedes Element mit der Eigenschaft dienst-<name> bietet diese Liste an.
Angebot: (Text, Preis, Wirkung). Mehrere Wirkungen mit | trennen, siehe Aktionen.wirke_dienst."""

DIENSTE = {
 'dealer': ('Psst. Was brauchste, Bruder?', [
    ('Gramm Weed', 10, 'ding:Weedtüte'), ('Fertig gedrehter Joint', 12, 'ding:Joint'), ('Haschplatte', 25, 'ding:Haschisch'),
    ('Zauberpilze', 20, 'ding:Pilzkopf'), ('Was zum Wachbleiben', 30, 'ding:Koks'), ('Kommission: 100 rein, vielleicht 200 raus', 100, 'wette:2:.6'), ('Ich will dir was verkaufen', 0, 'kauf')]),
 'grow': ('Alles für den grünen Daumen!', [
    ('Growbox komplett', 120, 'ding:Growbox'), ('Hanfpflanze im Topf', 30, 'ding:Hanf im Topf'), ('Samen', 8, 'ding:Hanfsamen'),
    ('Dünger', 10, 'ding:Dünger'), ('Growlampe', 45, 'ding:Growlampe'), ('Ernte abkaufen lassen', 0, 'kauf')]),
 'spaeti': ('Moin. Tüte brauchst du?', [
    ('Kaltes Bier', 2, 'ding:Bier'), ('Kippen', 8, 'ding:Zigarette'), ('Longpapes', 2, 'ding:Longpaper'), ('Mate', 3, 'ding:Mate'),
    ('Chips', 3, 'ding:Chips'), ('Feuerzeug', 1, 'ding:Feuerzeug'), ('Rubbellos', 5, 'wette:6:.14'), ('Paket abholen', 0, 'zufall')]),
 'essen': ('Mit alles und scharf?', [
    ('Döner mit alles', 7, 'ding:Döner'), ('Pizza', 9, 'ding:Pizza'), ('Pommes', 4, 'ding:Pommes'), ('Cola', 3, 'ding:Cola'), ('Essen für alle Umstehenden', 40, 'ding:Döner+Burger+Pizza')]),
 'bar': ('Was darf’s sein?', [
    ('Bier', 4, 'ding:Bier'), ('Kurzer', 3, 'ding:Schnaps'), ('Cocktail', 9, 'ding:Cocktail'), ('Lokalrunde', 60, 'runde'), ('Gerüchte hören', 10, 'info')]),
 'club': ('Steht ihr auf der Liste?', [
    ('Eintritt', 15, 'st:tanz'), ('Flaschenservice', 120, 'ding:Sekt+Wodka+Energydrink'), ('VIP-Bereich mit Aufpasser', 180, 'crew:Bodyguard'), ('DJ schmieren', 30, 'runde')]),
 'shisha': ('Setz dich, Bruder. Kopf ist frisch.', [
    ('Shisha Doppelapfel', 15, 'ding:Shisha'), ('Tee aufs Haus', 0, 'ding:Tee'), ('Hinterzimmer: Poker', 50, 'wette:2.2:.46'), ('Gerüchte hören', 10, 'info')]),
 'barber': ('Einmal wie immer?', [
    ('Frischer Schnitt oder neuer Look', 25, 'look'), ('Bart, Handtuch, Kopfmassage', 15, 'heil:60'), ('Cool sein (Sonnenbrille)', 20, 'ding:Sonnenbrille')]),
 'tattoo': ('Tut kaum weh. Versprochen.', [
    ('Tattoo stechen lassen', 80, 'st:stark|text:Frisch gestochen. Du fühlst dich doppelt so stark!'), ('Neuer Look', 40, 'look'), ('Tattoo überstechen', 120, 'st:stark|heil:100')]),
 'massage': ('Einmal komplett verspannt, ja?', [
    ('Rücken durchkneten', 40, 'heil:100'), ('Hot Stone', 60, 'heil:100|st:high'), ('Eisbad', 20, 'heil:50|st:schub')]),
 'rotlicht': ('Na, Süßer? Diskretion ist Ehrensache.', [
    ('VIP-Zimmer', 80, 'zensiert'), ('Begleitung für den Abend', 100, 'crew:Escort'), ('Schampus an der Bar', 45, 'ding:Sekt'), ('Nur reden', 20, 'heil:40|text:Eine Stunde geredet. Tat richtig gut.'), ('Schutz fürs Haus übernehmen', 0, 'wellen')]),
 'hehler': ('Ich frag nicht, wo’s herkommt.', [
    ('Ding in deiner Hand verkaufen', 0, 'kauf'), ('Goldkette', 100, 'ding:Goldkette'), ('Rolex, fast echt', 60, 'ding:Fake Uhr'), ('Bolzenschneider', 25, 'ding:Bolzenschneider'), ('Überraschungskiste', 50, 'zufall')]),
 'waffen': ('Du hast mich nie gesehen.', [
    ('Pistole', 100, 'ding:Pistole'), ('Schrotflinte', 180, 'ding:Schrotflinte'), ('Maschinenpistole', 250, 'ding:Maschinenpistole'), ('Baseballschläger', 20, 'ding:Baseballschläger'),
    ('Molotowcocktail', 30, 'ding:Molotowcocktail'), ('Kugelsichere Weste', 80, 'weste:100'), ('Bazooka', 600, 'ding:Bazooka')]),
 'security': ('Wer macht Stress?', [
    ('Bodyguard mieten', 150, 'crew:Bodyguard'), ('Zwei Schläger mieten', 220, 'crew:Straßenschläger+Straßenschläger'), ('Bluthund leihen', 90, 'crew:Bluthund')]),
 'inkasso': ('Irgendwer schuldet dir doch was.', [
    ('Schulden eintreiben lassen', 50, 'wette:2.5:.6'), ('Schläger mieten', 120, 'crew:Straßenschläger'), ('Selbst eintreiben gehen', 0, 'wellen')]),
 'kredit': ('Zinsen? Reden wir später drüber.', [('300 € leihen, die Eintreiber kommen später', 0, 'kredit')]),
 'waesche': ('Hier wird alles sauber.', [
    ('100 € waschen', 100, 'wette:1.5:.8'), ('500 € waschen', 500, 'wette:1.5:.8'), ('Spuren rauswaschen', 60, 'hitze:2')]),
 'wetten': ('Heute Quote des Jahrhunderts!', [
    ('20 € auf den Favoriten', 20, 'wette:1.6:.6'), ('20 € auf Unentschieden', 20, 'wette:3:.3'), ('20 € auf den Außenseiter', 20, 'wette:9:.1'), ('200 € Kombiwette', 200, 'wette:5:.18')]),
 'casino': ('Rien ne va plus.', [
    ('50 € auf Rot', 50, 'wette:2:.48'), ('50 € auf die 20', 50, 'wette:30:.03'), ('Einarmiger Bandit', 10, 'wette:12:.07'), ('Blackjack, hoher Tisch', 200, 'wette:2:.49')]),
 'huetchen': ('Wo ist die Kugel? Ganz einfach!', [('20 € setzen: links', 20, 'wette:3:.2'), ('20 € setzen: Mitte', 20, 'wette:3:.2'), ('20 € setzen: rechts', 20, 'wette:3:.2')]),
 'knacker': ('Kein Schloss hält mich auf.', [('Dietrich', 30, 'ding:Dietrich'), ('Tresor besorgen und knacken', 90, 'wette:3:.5|hitze:-1'), ('Generalschlüssel', 80, 'ding:Generalschlüssel')]),
 'papiere': ('Wie willst du heißen?', [('Neue Identität', 200, 'sauber|look'), ('Falscher Pass', 60, 'ding:Falscher Pass|hitze:1')]),
 'info': ('Von mir hast du das nicht.', [('Tipp kaufen', 15, 'info'), ('Funk abhören', 60, 'hitze:2'), ('Verraten, wer Stress sucht', 0, 'wellen')]),
 'fahrer': ('Wohin so eilig?', [
    ('Taxi', 20, 'ding:Taxi'), ('Fluchtwagen', 120, 'ding:Sportwagen|hitze:2'), ('Limousine', 150, 'ding:Limousine'), ('Motorrad', 90, 'ding:Motorrad'), ('Hubschrauber chartern', 400, 'ding:Hubschrauber')]),
 'werkstatt': ('Der läuft wieder wie neu. Fast.', [
    ('Auto in der Nähe tunen', 80, 'tuning'), ('Sportwagen kaufen', 350, 'ding:Sportwagen'), ('E-Scooter', 30, 'ding:E-Scooter'), ('Brechstange', 15, 'ding:Brechstange')]),
 'anwalt': ('Sagen Sie jetzt nichts.', [('Akte verschwinden lassen', 150, 'sauber'), ('Kurz beraten lassen', 50, 'hitze:1'), ('Gegenseite verklagen', 100, 'wette:3:.45')]),
 'polizei': ('Was gibt’s?', [('Schmiergeld im Umschlag', 120, 'sauber'), ('Donuts vorbeibringen', 15, 'hitze:1'), ('Beschlagnahmtes ersteigern', 60, 'zufall')]),
 'arzt': ('Der Nächste bitte.', [('Zusammenflicken', 30, 'heil:100'), ('Cannabis auf Rezept', 20, 'ding:Weedtüte'), ('Spritze für zwischendurch', 40, 'st:stark'), ('Schmerztabletten', 10, 'ding:Schmerztabletten')]),
 'apotheke': ('Haben Sie ein Rezept?', [('Schmerztabletten', 10, 'ding:Schmerztabletten'), ('CBD-Öl', 25, 'ding:CBD-Öl'), ('Pflaster', 5, 'ding:Pflaster'), ('Aufputschmittel', 35, 'st:schub'), ('Wachstumstrank unterm Tresen', 70, 'st:wachs')]),
 'putzen': ('Hier war nie jemand.', [('Tatort reinigen', 60, 'putzen|hitze:2')]),
 'orakel': ('Ich sehe … Rauch. Sehr viel Rauch.', [('Zukunft lesen', 15, 'info'), ('Glück einkaufen', 50, 'wette:4:.3'), ('Fluch aufheben', 30, 'heil:100')]),
 'training': ('Deckung hoch!', [('Training', 30, 'st:stark'), ('Boxsack', 40, 'ding:Boxsack'), ('Boxhandschuhe', 15, 'ding:Handschuh'), ('Käfigkampf', 0, 'wellen')]),
 'studio': ('Rec läuft.', [('Track aufnehmen', 50, 'wette:4:.35'), ('Beat kaufen', 30, 'ding:Ghettoblaster'), ('Mikro', 20, 'ding:Mikrofon')]),
 'schmuggel': ('Vom Laster gefallen.', [('Überraschungskiste', 50, 'zufall'), ('Drei Überraschungskisten', 120, 'zufall|zufall|zufall'), ('Ware über die Grenze bringen', 100, 'wette:2.5:.5|hitze:-1')]),
 'boss': ('Du willst also dazugehören.', [('Auftrag annehmen', 0, 'wellen'), ('Schutzgeld zahlen', 100, 'sauber'), ('Leute mieten', 200, 'crew:Straßenschläger+Bodyguard')]),
 'reden': ('Erzähl mal, was ist los?', [('Reden', 0, 'heil:40|hitze:1')]),
 'handy': ('Wen willst du anrufen?', [
    ('Dealer: Kurier schicken', 30, 'ding:Weedtüte+Joint'), ('Pizza bestellen', 12, 'ding:Pizza'), ('Taxi rufen', 20, 'ding:Taxi'), ('Jungs rufen', 220, 'crew:Straßenschläger+Straßenschläger'),
    ('Anwalt anrufen', 150, 'sauber'), ('Stress anfangen', 0, 'wellen')]),
}

INFOS = ['Der Boxsack verzeiht alles. Übt da eure Kombos.', 'Der dritte Schlag in Folge haut am härtesten rein.', 'Rollen macht euch kurz unverwundbar.', 'Seht ihr ein rotes „!“, holt der Gegner aus.',
         'Wer Unschuldige umhaut, hat bald die Bullen am Hals.', 'Tippt „riesiger Magnet“, wenn Autos im Weg stehen.', 'Zwei Portale sind miteinander verbunden.', 'Geschenke zum Boss, Anwalt zur Akte. So läuft das hier.',
         'Alle fünf Wellen kommt ein Endboss. Nehmt was Großes mit.', 'Weste an, dann erst reden.', 'Ein Schwarzes Loch gewinnt jeden Streit.']
SPRUECHE = {
 'mensch': ['Was guckst du?', 'Hast du mal Feuer?', 'Läuft bei dir.', 'Ich kenn euch doch von irgendwo.', 'Früher war hier alles Beton.', 'Muss los, Digga.', 'Riecht ihr das auch?', 'Der Späti hat wieder erhöht.', 'Schöner Tag für Quatsch.'],
 'kifft': ['Bruder, das ist reines Ott.', 'Ich hab grad den Mond verstanden.', 'Hat wer Snacks?', 'Zieh langsam, der ist stark.', 'Was wollt ich grad sagen?'],
 'polizei': ['Allgemeine Verkehrskontrolle.', 'Weitergehen, hier gibt’s nichts zu sehen.', 'Riecht das hier nach Hanf?'],
 'geldgeil': ['Zeit ist Geld.', 'Interesse an einem Geschäft?', 'Nur Bares ist Wahres.']}

VIERTEL = [('Trap House', 160), ('Späti', 1130), ('Barbershop', 1410), ('Wettbüro', 1690), ('Laufhaus', 1980), ('Shishabar', 3150), ('Waffenladen', 3450),
           ('Dealer', 560), ('Kumpel', 340), ('Zuhälter', 1890), ('Hippie', 900), ('Rapper', 1280), ('Frau', 1500), ('Hütchenspieler', 1560), ('Bodyguard', 2130), ('Oma', 1000), ('Hund', 700),
           ('Sofa', 285), ('Bong', 340), ('Joint', 430), ('Handy', 610), ('Ghettoblaster', 480), ('Boxsack', 740), ('Baseballschläger', 650), ('Pistole', 690),
           ('Hanf im Topf', 850), ('Hanf im Topf', 930), ('Mülltonne', 990), ('Sportwagen', 1330), ('E-Scooter', 1050)]
WELLEN = [['Straßenschläger', 'Taschendieb'], ['Straßenschläger', 'Gang Mitglied', 'Bluthund'], ['Clanmitglied', 'Gang Mitglied', 'Bankräuber'],
          ['Clanmitglied', 'Auftragskiller', 'Ninja', 'Horrorclown'], ['Auftragskiller', 'Zombie', 'Clanmitglied', 'Knacki', 'Bluthund']]
