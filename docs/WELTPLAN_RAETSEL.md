# Cogwild – Rätsel- und Aufgabendesign „Klapperklippen XL“

Ergänzt `WELTPLAN_XL.md` und `WELTPLAN_GEBIETE.md`. Abhängigkeitsgrafen: `docs/raetsel_moor.png`, `docs/raetsel_glockenwerk.png`.

**Grundsatz:** Kein Zahnrad gibt es mehr für „hinlaufen und hochklettern“. Jedes Zahnrad ist eine **Aufgabenkette**, die man
verstehen, planen und in der richtigen Reihenfolge lösen muss – über mehrere Ebenen, Uhrzeiten und oft über Gebietsgrenzen hinweg.
Vorbild ist die Adventure-Rätsel-Denkweise, die die Banjo-Reihe stark gemacht hat: Hinweise finden, Gegenstände kombinieren,
Maschinen verstehen, Zustände der Welt verändern.

## 1. Wie viel komplexer? (gemessen, nicht geschätzt)

| Kennzahl | Klapperklippen heute | Ziel je Gebiet |
|---|---|---|
| Schritte bis zu einem Zahnrad | 1–2 | **5–9** |
| Zahnräder, die von anderen Aufgaben abhängen | 0 | **≥ 60 %** |
| Weltzustände, die für Lösungen geplant werden müssen | 0 | **3–4** (Uhrzeit, Wasserstand, Maschinen, Bewohner) |
| Tragbare Gegenstände im Gebiet | 0 | **6–10** |
| Aufgaben über Gebietsgrenzen | 0 | **2–3** |
| Hinweise, die man in der Welt beobachten muss | 0 | **≥ 4** |
| Lösungswege pro Kernrätsel | 1 | **oft 2** (z. B. Pip-Weg oder Rusty-Weg) |

Zusammen ergibt das etwa die zehnfache Rätsel-Tiefe: rund 5× mehr Schritte, und jeder Schritt hängt zusätzlich von Zuständen,
Gegenständen und anderen Aufgaben ab.

## 2. Rätsel-Baukasten 2.0 (neue Bausteine)

Vorhanden: Kurbel, Buddelstelle, Zielscheibe, Gegnergruppe, sprengbarer Fels, LogicCounter. Neu, alle als `Triggerable`-Erweiterungen:

- **Tragen & Einsetzen:** Gegenstände aufheben (Rusty trägt schwer, Pip trägt leicht im Schnabel), in Halterungen einsetzen. Beispiele: Hemmung, Sicherung, Ventilrad, Laterne, Notenrolle, Glocken-Klöppel, Gewicht.
- **Tauschketten:** Bewohner tauschen Gegenstand gegen Gegenstand (Moorperle → Seil → Floß …).
- **Wasser-Logik:** Becken mit Wasserstand, Schleusen, Ventile, Pumpen; Wasser fließt sichtbar von Becken zu Becken.
- **Getriebe:** Zahnräder auf Achsen setzen, Drehrichtung und Übersetzung zählen (zwei Räder = Richtung dreht sich um).
- **Licht:** Spiegel drehen, Linsen bündeln, Kristalle färben Licht; Lichtstrahl als Laufbrücke oder als Schalter.
- **Schall:** Glocken, Frösche, Rohre mit Tonhöhen; Melodien als Schlüssel, Echo verrät verborgene Räume.
- **Gewicht & Gegengewicht:** Waagen, Aufzüge, Brücken, die nur mit passendem Gewicht (Kiste, Golem, Rusty, Wasser) halten.
- **Dampfdruck:** Kessel füllen, Druck in Rohrnetz leiten, Ventile in richtiger Reihenfolge öffnen.
- **Signale:** Leitungen vom Schalter zur Maschine verfolgen, Weichen und Kabel umstecken (UND/ODER/NICHT als sichtbare Bauteile).
- **Uhrzeit als Schlüssel:** Türen, Plattformen, Gegner und Bewohner haben Fahrpläne; Lösungen müssen über Zeitwechsel geplant werden.
- **Beobachtung:** Hinweise in der Welt (Uhren mit stehengebliebener Zeit, Wandbilder, Muster von oben, Schatten zur bestimmten Stunde).
- **Begleiter:** Figuren folgen, schieben, tragen, schwimmen – nur unter Bedingungen (Licht, Geräusch, Uhrzeit).
- **Duo-Rätsel:** Pip und Rusty getrennt; einer hält, der andere handelt; Rätsel mit Wechsel zwischen beiden.

**Hilfe statt Frust:** Pip gibt auf Wunsch einen Tipp in 3 Stufen (Richtung → Werkzeug → Lösung), und ein **Rätselbuch** im Menü
notiert jeden gefundenen Hinweis. So bleiben die Rätsel schwer, ohne dass jemand festsitzt.

## 3. Aufgabenketten je Gebiet

Schreibweise: Schritte mit „→“, **[Z]** = Zahnrad, **[BS]** = Bauplan-Seite, **(braucht …)** = Abhängigkeit.

### Tick-Tack-Moor (Grafik: `raetsel_moor.png`)
1. **Versunkene Schleusen [Z]:** Bei Ebbe Schleusenhaus erreichen → 3 Becken der Uhrmacher-Stadt über 3 Schleusen leer pumpen;
   Reihenfolge zählt, sonst läuft das Wasser zurück → zuletzt die Hauptschleuse bei Flut öffnen, damit der Druck das Tor aufdrückt →
   Werkstatt trocken, darin der **Tresor**.
2. **Uhrmacher-Tresor [Z]** (braucht 1): Code = die Zeit, die die drei stehengebliebenen Uhren im Pfahldorf zeigen → eine ist mit
   Schlamm verdeckt (Stampfer), eine hängt im Kronendach (nur von oben lesbar), eine spiegelt sich im Wasser (Ziffern umgedreht lesen) →
   im Tresor: **Hemmung**, Zahnrad.
3. **Kuckucksuhr [Z]** (braucht Hemmung): das Gitter im Stumpf hängt an einer Zugschnur zur Zielscheibe (Muttern-Spucker); die Messingröhre ist nur ein Vorgeschmack auf Welt 3 (Pip-Solo bei Mira) → Rusty trägt die
   Hemmung über die Wurzelbögen hinauf → Uhr läuft; der Kuckuck öffnet zu jeder Uhrzeit eine andere Etagentür →
   die 4 Etagen nur durch passendes Umstellen der Zeiger-Kurbel draußen nacheinander durchqueren → Zahnrad im Uhrkopf.
4. **Frosch-Chor [Z]:** Notenrolle ist in 3 Teile zerrissen (Krötenhöhle, Kronendach, Glühwürmchen-Nest nur nachts) → zusammensetzen →
   6 Frösche sitzen auf treibenden Seerosen; Strömung über 2 Ventile so lenken, dass sie in Notenreihenfolge liegen →
   Melodie durch Anstupsen spielen → Krötenkönig öffnet den Thronsaal.
5. **Laternen fürs Dorf [Z]:** Laternenmacher braucht Glühwürmchen (nachts mit Pips Netz), Schilf-Docht (Ramm-Faust) und Moorgas
   (Gasblase an Blubberstellen fangen, bevor sie platzt) → 5 Laternen in Farbfolge aufhängen; die Reihenfolge zeigt ein Wandbild im Thronsaal (braucht 4).
6. **Nebel-Labyrinth [Z]** (braucht 5): Das Tor ist nur morgens offen, die Glühwürmchen-Spur nur nachts sichtbar → Glühwürmchen nachts
   ins Glas fangen, morgens im Labyrinth freilassen, sie fliegen zum Ausgang → unterwegs drei Nebelwände per Laterne zurückdrängen.
7. **Moorbert begleiten [Z]:** Das Krokodil folgt nur dem Ticken eines Weckers (Tauschkette: Moorperle → Fischer → Wecker) →
   Weg führt durch zwei Stellen, die nur bei Flut schwimmbar sind, und über eine Klappbrücke, die nur mit Gegengewicht hält
   (Torf-Golem anlocken und auf die Waage locken) → am Moorzeiger angekommen.
8. **Moorzeiger aufrichten [Z] = Oma Rosi** (braucht 7): Der schiefe Turm muss mit 3 Seilen an Wurzelanker gezogen werden:
   eine Winde auf den Kronen, eine im Pfahldorf, eine unter Wasser – die zieht nur Moorbert → aufgerichtet drehen die Zeiger-Plattformen
   im Turm mit der Uhrzeit → Aufstieg mit Zeitwechseln → Rosi befreit (Enterhaken, Gleitkappe).
9. **Floß-Stromschnelle [Z]:** 4 Stämme mit Ramm-Faust fällen (treiben bei Flut weg – erst bei Ebbe schlagen!), Seil von Rosi →
   Floß bauen → Rennen mit 3 Schleusentoren, die man unterwegs mit dem Muttern-Spucker öffnen muss → Abzweigung in die Geheimgrotte.
10. **Boss Sumpfkönig Quaakhart [Z]** (braucht 8): Arena wechselt Wasserstand; der Boss ist nur verwundbar, wenn seine Uhrwerk-Krone
    steht → Pip schießt Muttern in das Kronenrad, Rusty stampft; Phase 3 nur mit Enterhaken.
- **Prüfungskammer [BS]:** Seerosen-Pfad, der nur im Takt der Froschmelodie trägt.
- **Querverbindungen:** Glas für die Glühwürmchen gibt es auch in der Fabrik-Kantine (zweiter Lösungsweg); Fabrik-Pumpen aus → Moor +3 m.

### Bimmelberg & Glockenwerk (Grafik: `raetsel_glockenwerk.png`)
1. **Zahnrad-Aufzug [Z]:** Der Zentralschacht hat 4 Etagen; jede braucht ein Getriebeteil → auf jeder Etage liegt ein Teil hinter einem
   eigenen Rätsel (2–5) → Teile einsetzen, Übersetzung so wählen, dass der Korb nach oben fährt (falsche Richtung lässt ihn abstürzen).
2. **Minenstadt-Strom [Teil 1]:** Wasserrad im unterirdischen Fluss steht → Damm oben (außen, Almbach) umleiten → Fluss läuft →
   Strom per Signal-Leitungen zu 3 Stadtvierteln verteilen; nur 2 gleichzeitig möglich, das dritte über eine Weiche umschalten.
3. **Dampfhalle [Teil 2]:** Kessel mit Schnee füllen (außen am Gletscher, nur mittags tauend → nachts gefrorene Blöcke tragen) →
   Druck in 5 Rohren in richtiger Reihenfolge öffnen; ein Rohr ist undicht (Pip flickt von innen).
4. **Pendelhalle [Teil 3] + Mira [Z]:** Pendel schwingen im Takt der Inseluhr → je Uhrzeit andere Sprungfolge →
   Miras Käfig hängt am größten Pendel; das Pendel muss angehalten werden, indem man ein Gegengewicht (Erzlore) in den Ausgleich fährt.
5. **Gießerei [Teil 4]:** Glockenform zusammensetzen (3 Formteile auf 3 Etagen) → Metall aus Schmelzhalle per Lore-Weichen liefern.
6. **Riesenglocke aufhängen [Z]** (braucht 1, 5): neuer Klöppel aus der Gießerei → mit dem Aufzug hinauf → Glockenstuhl 3 Etagen
   mit Seilzug-Rätsel (2 Flaschenzüge, Gewichtsverhältnis) → Glocke schlägt; löst Fernwirkungen in Schlucht und Rostwald aus.
7. **Lawinen-Aufstieg [Z]:** Die Glocke löst zur vollen Stunde Lawinen aus → Weg über Schutzfelsen planen; mit der Uhrzeit-Kurbel
   eine „stille Stunde“ wählen, in der nur kleine Lawinen kommen.
8. **Seilschaft retten [Z]:** 4 Bergsteiger an Wänden, jeder braucht etwas anderes: Seil, Haken, warme Suppe (Almhütte, muss heiß
   ankommen → schneller Weg nötig), Brille (nachts verloren, glitzert nur nachts).
9. **Wetterstation [Z]:** Windfahne, Barometer, Thermometer reparieren → Anzeige verrät die Uhrzeit für den Gletscher-Abstieg.
10. **Gletscherspalten [Z]** (braucht 9): Abstieg in die Spalte nur zur angezeigten Zeit, wenn Eisbrücken tragen → Eishöhle mit Spiegeln,
    die Licht auf eingefrorenes Zahnrad bündeln → schmilzt frei.
11. **Lorenrennen [Z]**, **Ziegenbock-Rennen [Z]**, **Schlittenrennen [Z]** (Abkürzungen nur, wenn vorher Weichen gestellt wurden).
12. **Boss Gletscherkoloss [Z]:** nur verwundbar, wenn die Glocke schlägt und er erstarrt → Uhrzeit-Kurbel als Waffe.
- **Prüfungskammer [BS]:** Pendel-Parcours ohne Boden, mit Takt-Wechsel.

### Fabrik der Baronin
1. **Streik [Z]:** 5 Arbeiter überzeugen – jeder will etwas anderes (Kantinen-Rezept, Ersatz-Schraubenschlüssel, Beweis, dass die
   Maschine gefährlich ist (Foto im Kontrollraum), Pause per Sirenen-Umstellung, Brief an Familie im Hub). Streik legt Fließbänder still → neue Wege.
2. **Kontrollraum [Z]:** Signal-Schaltpult mit UND/ODER/NICHT-Bauteilen; Leitungen durch die ganze Halle verfolgen, um herauszufinden,
   welcher Schalter welche Maschine steuert → Wachroboter aus, Kran an.
3. **Kran-Greifer [Z]** (braucht 2): Kisten so stapeln, dass sie Treppe und Gegengewicht zugleich bilden.
4. **Lackiererei [Z]:** Farben mischen (Rot+Gelb …) nach Vorlage auf Plakat; falsche Farbe macht Sprungplattformen rutschig.
5. **Schlot-Aufstieg [Z]:** Dampfstöße im Inneren je Schicht unterschiedlich → Uhrzeit für den richtigen Takt wählen.
6. **Ölsee entgiften [Z] = Tante Lotte:** 3 Filter einsetzen (aus Presswerk, Rohrlager, Kantine) → Pumpen in richtiger Reihenfolge →
   Lotte im Ölsee-Tank (Taucherglocke).
7. **Presswerk [Z]:** Pressen im Takt; Pip legt Holzklötze in die Pressen, um sie zu blockieren.
8. **Großmaschine sabotieren [Z]** (braucht 1, 2, 6): 3 Hauptschalter in 3 Ebenen gleichzeitig → Rusty hält, Pip fliegt, Zeitlimit.
9. **Pumpen abschalten [Z]:** wirkt ins Moor (Wasser +3 m).
10. **Vorarbeiter-Boss [Z]:** Kampf auf Fließbändern, deren Richtung man umschaltet.
- **Prüfungskammer [BS]:** Förderband-Labyrinth mit Richtungsschaltern.

### Kurbelhain (Hub)
1. **Inseluhr innen [Z]:** Uhrwerk steht → 3 Zahnräder in der richtigen Übersetzung setzen, damit Minuten- und Stundenzeiger richtig
   laufen; Pip prüft im Zifferblatt.
2. **Rattenbande [Z]:** Ratten im Zahnradkeller nur mit Käse-Köder in die Falle locken; Käse muss aus 3 Quellen kombiniert werden.
3. **Dächerrennen [Z]:** gegen Postbote Pfeif; Abkürzungen nur über vorher gespannte Wäscheleinen.
4. **Brunnen-Abstieg [Z]:** Brunnen leer pumpen (Wasser-Logik) → Ketten-Rätsel nach unten.

### Glimmerschlucht
1. **Lichtbrücken [Z]:** 4 Spiegel auf 3 Felsbändern so drehen, dass das Abendlicht eine Brücke über die Schlucht wirft.
2. **Maulwurf-Familie [Z]:** 5 Maulwürfe, die einander nicht mögen – Wohnhöhlen so verteilen, dass keine Streithähne nebeneinander wohnen (Logik-Rätsel nach Hinweisen).
3. **Echo-Rätsel [Z]:** Rufen an 4 Stellen; aus dem Echo-Muster die verborgene Kammer orten, dann sprengen.
4. **Damm öffnen [Z]:** wirkt ins Tiefenwerk (unterirdischer Fluss).
5. **Gondelbahn [Z]:** Gondeln mit Gewichten ausbalancieren, damit die Gegengondel steigt.
6. **Wasserfall-Nischen [Z]:** Wasserfall per Schleuse oben kurz abstellen – dann öffnen sich die Nischen nur 20 s.
7. **Kristallgrotte [Z]:** Kristalle nach Tonhöhe ordnen (Schall).
8. **Gegenlicht-Schießen [Z]:** Ziele nur als Schatten sichtbar, zur richtigen Stunde.

### Rostwald
1. **Holzfäller-Maschine [Z]:** Getriebe umbauen, damit sie rückwärts läuft und Bäume pflanzt.
2. **4 Holzfäller [Z]:** jeder in einem anderen Zustand (schläft nachts, versteckt sich mittags, sitzt in Falle, braucht Medizin aus Eulen-Bibliothek).
3. **Eulen-Bibliothek [Z]:** Bücher nach Hinweisen ordnen (Zahlen auf Buchrücken = Uhrzeiten).
4. **Specht-Rhythmus [Z]:** Rhythmus von 3 Spechten kombinieren.
5. **Wurzel-Labyrinth [Z]:** Wurzeln wachsen je Uhrzeit anders.
6. **Eichel-Lieferung [Z]:** über Seilrutschen-Weichen, die man vorher stellt.
7. **Baumdorf-Fest [Z]:** Auftragskette mit 5 Bewohnern.
8. **Wipfelrennen [Z]:** Abkürzungen über Enterhaken-Ösen.

### Tiefenwerk
1. **Inselherz [Z]:** das größte Getriebe-Rätsel des Spiels: 9 Räder, 3 Achsen, Antrieb von Wasserrad (braucht Damm der Schlucht) → schaltet die Stillstand-Stellung frei (10 s Zeit anhalten).
2. **Kristall-Echo [Z]**, 3. **Strömungs-See [Z]**, 4. **Weichen-Rätsel der Minenbahn [Z]**, 5. **Funken-Ratten-Nest [Z]** (Licht vertreibt sie),
6. **Verschüttete Wichtel [Z]** (Gewicht von Felsen umverteilen), 7. **Pilzgarten [Z]** (Pilze wachsen nur bei passendem Licht/Wasser), 8. **Dunkler Gang [Z]** (nur mit Laterne aus dem Moor).

### Klapperklippen (Umbau der vorhandenen 10 Zahnräder)
Jedes vorhandene Zahnrad bekommt 3–5 zusätzliche Schritte, z. B. Leuchtturm-Licht nur mit Linse aus dem Wrack (bei Flut gehoben),
Schatzkarte mit falschen X, die nur bei Ebbe sichtbar sind, Windmühle mit verstellbaren Flügeln (Wind-Richtung je Uhrzeit).

### Wolkenreich und Rostturm
Wolkenreich (6): Wettermaschine mit Signal-Logik, Luftschiff-Teile aus 3 Gebieten, Ring-Gleitflug mit Wind-Umstellung …
Rostturm (4): Jedes Stockwerk ist eine Prüfung aus den Rätselarten der Gebiete; die Baronin nutzt Uhrzeit, Wasser und Licht gegen Rusty.

## 4. Was das technisch bedeutet

Neue Skripte (je < 150 Zeilen, Werte in Resources, Texte in `dialogues.csv`): `carryable.gd`, `socket.gd`, `trade_npc.gd`, `water_basin.gd`,
`gear_axle.gd`, `light_beam.gd`, `mirror.gd`, `sound_source.gd`, `weight_plate.gd`, `steam_valve.gd`, `signal_wire.gd`, `logic_gate.gd`,
`world_clock.gd` (Autoload für Uhrzeit), `schedule.gd`, `follower.gd`, `hint_system.gd`, `puzzle_journal.gd`, Speicherstand pro Rätselschritt.
Jedes Rätsel bekommt einen automatischen Test, der es mit echter Eingabe löst (wie heute kk2a–c).
