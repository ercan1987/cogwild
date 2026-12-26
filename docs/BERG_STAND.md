# Der Berg (Klapperklippen 3.0) – Stand

Entwurf und Reihenfolge: [`KLAPPERKLIPPEN_3.md`](KLAPPERKLIPPEN_3.md). Konzeptbilder: [`konzept/level/kk3/`](konzept/level/kk3/README.md).
Spielbar: <https://ercan1987.github.io/cogwild/berg/> (am PC: `godot --path . -- --berg`).
Mit geschenktem Flug zum Ausprobieren: <https://ercan1987.github.io/cogwild/flug/> (am PC: `-- --flug`).

## Auftrag (26.12.2026)

Zum Gesamtbild `01_gesamtansicht.jpg`: „Ich finde das als Grundkonzept und Aufbau sehr gut, wobei die restlichen Bauteile aus den
anderen Screens die einzelnen Bereiche verdeutlichen könnten. Bitte bauen.“

Daraus folgt: Die **Form folgt dem Gesamtbild** (hoher Turm in Stufen, schlanker als im geschriebenen Entwurf), jeder Gürtel bekommt
die Bauteile aus seinem Konzeptbild als Erkennungszeichen. Die vier offenen Entscheidungen aus dem Entwurf gelten wie vorgeschlagen.

## Was steht (Schritt K1, außen – 26.12.2026)

Der ganze Berg von außen, vom Ankunftssteg bis zum Gipfel begehbar, im Look der Grafikprobe.

- **Form:** Insel rund 300 × 340 m, sieben Stufen übereinander, Gipfel auf **362 m** (Oberkanten 20, 70, 130, 200, 270, 330, 362 m).
  Jede Stufe hat einen eigenen gelappten Umriss, Gesteinsbänder, Buchten und eine Kante mit tiefer liegenden Abschnitten (21 Scharten).
- **Hauptweg:** 2.388 m vom Steg zum Gipfel, im Zickzack über die Südseite: je Gürtel Rampen (17–22°) und Balkone an der Wand,
  oben ein Ankunftsplatz. 104 Anbauten (Rampen, Balkone, Becken, Simse), 21 freie Felsen (Leuchtturmfels, Klippen, schwebende Felsen).
  117 Schrauben zeigen auf den Rampen den Weg, auf dem Gipfel wartet ein Zahnrad.
- **Erkennungszeichen je Gürtel:** 1 Ankunftssteg mit Boot, Pfahlhafen, Leuchtturm · 2 Windmühlen, Höfe, Heuhaufen · 3 Riesenbäume mit
  Baumhäusern · 4 Wasserfall-Kaskade mit Becken, Palmen, Rastplätze · 5 Stollen, Kräne, Kisten, Messingräder an der Wand ·
  6 Blitzableiter, Horste, Wolkenring, schwebende Felsen · 7 Uhrturm.
- **Aufzug (Platzhalter):** sieben Plattformen außen am Berg, je eine pro Stufe. Sie fahren an der Wand hinauf, über die Kante und
  setzen auf der Schulter auf (zwei halten vor der Kante, weil die Schulter dort schmal ist). Noch eine schlichte Scheibe.
- **Einstieg:** Beim ersten Betreten fliegt die Kamera vom Uhrturm am Berg hinunter bis hinter die Figur (Springen überspringt).
- **Bewuchs:** 68.500 Pflanzen am PC, 9.500 im Browser (Gras, Blumen, Farne, Büsche) – nicht auf dem Weg.

Noch **nicht** gebaut: Hallen im Berg, Untergrund (bis auf die Gezeitengrotte), Aufzug im Inneren; Aufgaben, Gegner und Bewohner gibt
es bisher nur in Zone 1.
Das folgt Zone für Zone (K2–K9).

## Zone 1: Ankunftsbucht und Muschelhafen (Schritt K2, Teil A – 26.12.2026)

Auftrag: „bitte weiterbauen“. Die Bucht ist die erste Zone mit Aufgaben, Bewohnern, Gegnern und Sammelsachen. Vier Zahnräder,
fünf Schraubwichtel, 33 Schrauben, zwei Schlüssel, eine Ölkanne, ein Aufzieh-Roboter.

| Station | Wo | Was man tut | Lohn |
| --- | --- | --- | --- |
| Ankunft | Steg und Strand | Bürgermeister Muschel erklärt, worum es geht; Wegweiser; Schraubenspur über den Steg | – |
| Brunos Käfig | erste Wiese am Hauptweg (9 m) | Schloss mit dem Stampfer knacken | **Ramm-Faust** (dreht die Leuchtturm-Kurbel) |
| Leuchtturm | Leuchtfels im Osten | Kurbel mit der Ramm-Faust aufziehen, zwölf Stufen hinauf, solange sie abläuft (36 s) | **Zahnrad**, Seilrutsche auf die erste Schulter |
| Hafenmeisterprüfung | Pfahlhafen | drei Zielscheiben mit Muttern treffen: am Kran, auf einem Dach, auf einem fahrenden Floß | **Zahnrad** |
| Wrack | Bucht zwischen Steg und Hafen | durch das Loch im Rumpf tauchen, Truhe mit dem Torpedo öffnen | **Zahnrad** |
| Klippensprung | fünf Trittfelsen westlich des Stegs | von Fels zu Fels hinaus, oben Stampfschalter | Wichtel, Ölkanne, Seilrutsche zurück |
| Kran-Ausguck | Hauptdeck | am Pfosten hinaufklettern | Honig, Überblick über die Ziele |
| Dächer | Hauptdeck und Deck 4 | Sprungmuscheln tragen über die Hütten | Honig, Wichtel |
| Mastkorb | Mast des Wracks | aus dem Wasser an den Mast springen, hinaufklettern | Wichtel, Schraube |
| Strandschatz | drei Stampfstellen im Sand | stampfen | Wichtel, zweimal Honig |
| Bonus-Fass | Weststrand | zwölf Rädchen in 30 Sekunden | Schlüssel |
| Käferplage | Strand am Hafensteg | drei Rostkäfer besiegen | Honig |
| Fähre | äußerstes Deck ↔ Leuchtfels | mitfahren | Schrauben |
| Äußerstes Deck | Pfahlhafen | an zwei Krabben-Kanonen vorbei | Schlüssel |
| Alle fünf Wichtel | – | Palme, Dach, Mastkorb, Sand, Klippe | **Zahnrad** beim Bürgermeister |

Neu im Spiel:

- **Schraubwichtel** (`scenes/gameplay/collectibles/wichtel.tscn`, Modell `assets/models/berg/wichtel.glb`): neue Sammelsache `wichtel` mit
  eigenem Symbol in der Anzeige.
- **Sammelziel** (`src/puzzles/collect_goal.gd`): meldet sich, sobald von einer Sammelsache genug beisammen sind – für den Rätsel-Baukasten.
- **Trittfelsen** in der Bucht (`berg_weg.buchtklippen`), **Wrack** mit Mastkorb und **Ausguck** am Kran (`tools/blender/berg/berg_hafen.py`),
  Hüttendächer sind jetzt fest.
- Orte der Zone stehen einmal in `tools/blender/berg/berg_orte.py`; Modelle und Level lesen dieselben Zahlen.
- Stationen: `tools/levelgen/berg/zone_hafen.py`. Texte: `data/dialogues.csv` (`kb_…`).

Prüfung: `tools/tests/berg_hafen_check.tscn` läuft jede Station mit der echten Steuerung ab (32 Prüfungen, alle bestanden): Die Figur
wird an die Station gesetzt und löst sie dann selbst. Zu Fuß geprüft sind die Wege Strand → Hauptdeck und Strand → Leuchtfels.
Einzelne Station: `… berg_hafen_check.tscn -- wrack`.

## Zone 1, Teil B: Gezeitengrotte und Rostzanges Riff (Schritt K2, Teil B – 26.12.2026)

Auftrag: „Ok bitte weiterbauen“. Die erste Höhle im Berg und der Boss der Bucht. Zwei Zahnräder, 18 Schrauben in der Grotte und 3 am
Riff, ein Schlüssel, zwei Ölkannen, ein Aufzieh-Roboter. Die Welt hat damit sieben Zahnräder (vier in Teil A, Grotte, Boss, Gipfel).

Die Grotte liegt im Fuß des Bergs neben dem untersten Wasserfall (Strand bei 80°). Seit dem Feinschliff vom 26.12.2026 sieht man
den Eingang vom Strand: Holztor in der Felswand, Plankenweg mit Schraubenspur, zwei Laternen am Anfang des Wegs, ein Schild.
Sie hat zwei Zustände: **Ebbe** (trockener Felsboden auf 3,2 m) und **Flut** (Wasser auf 9,6 m, knapp unter den Simsen auf 10,1 m).

| Station | Wo | Was man tut | Lohn |
| --- | --- | --- | --- |
| Eingang | Strand → Plankenweg → Tor neben dem Wasserfall | über die Planken durchs Holztor, 15 m den Gang hinauf zum Eingangssims | 8 Schrauben |
| Gezeiten-Kurbel | Eingangssims | mit der Ramm-Faust aufziehen: Die Flut steigt in 5 s und bleibt, solange die Kurbel abläuft (75 s). Die Restzeit steht am Bildschirm, der Griff läuft sichtbar zurück, die letzten 10 s ticken | – |
| Drei Simse | rund um die Hauptgrotte | bei Flut hinüberschwimmen und aus dem Wasser hüpfen | Uhrwerk-Schlüssel, Aufzieh-Roboter, Ölkanne, 3 Schrauben |
| Felsboden | Hauptgrotte | bei Ebbe vom Sprungbrett hinunter: Schraubenring, Stampfstelle, drei Seeigel | 8 Schrauben, Honig |
| Sprungmuschel | unter dem Sprungbrett | bei Ebbe zurück hinauf (Springen halten, zum Brett lenken) | Rückweg |
| Tauchgang | niedriger Gang nach Westen | bei Flut hindurchtauchen (Luftblasen in der Mitte), bei Ebbe hindurchlaufen | 3 Schrauben |
| Schmugglerlager | hinter dem Gang | bei Ebbe: Ölkanne und Honig zwischen den Kisten; bei Flut: auf den Lagersims | Ölkanne, Honig |
| Schmugglertruhe | Lagersims (nur bei Flut erreichbar) | mit der Ramm-Faust öffnen | **Zahnrad** |
| Kapitän Rostzange | Felsplatte im Westen der Bucht, Steg vom Strand bei 160° | drei Phasen wie in der alten Welt 1: stecken die Scheren fest, auf den Panzer stampfen | **Zahnrad** |

Wie die Höhle gebaut ist:

- **Hohlräume** stehen als Abstandsfeld in `tools/blender/berg/berg_grotte.py` (Hauptgrotte 38 × 28 × 15 m, Lager, niedriger Gang,
  fünf Nischen über dem Flutpegel, ansteigender Eingangsgang) und werden in `berg_fels.py` aus dem Fels geschnitten. Die Decke bleibt
  gut 4 m unter der ersten Schulter; der Hauptweg darüber ist unverändert (`berg_pruef.py`: 0 verschüttet, 0 ohne Boden).
- **Wände der Grotte** sind ein eigenes Netz (`FelsGrotte_innen_0_1`, 765 Dreiecke in der sparsamen Fassung), in der sparsamen Fassung
  dunkel gemalt; am PC rechnet die Sonne den Schatten, dazu sieben warme Lichter an den Laternen (`src/world/pc_light.gd`).
- **Einbauten** (`berg_grotte_bau.py`): Holztor, Sprungbrett, Laternen, 16 Stalagmiten (fest), 16 Stalaktiten, Kisten und Fässer – als
  eigenes Netz `BautenGrotte`.
- **Sichtbarkeit** (`src/world/interior_cull.gd`, Knoten `Grotte/Sichtbarkeit`): Das Spiel rechnet keine Verdeckung. Ist die Kamera in
  der Grotte, werden die Gürtel 2–7, die Fernform, der Bewuchs, Laub und Wolken ausgeblendet. Ist sie weiter als 13 m vom Tor weg,
  sind die Wände der Grotte, ihre Einbauten und das Laternenlicht aus (`inside`). Alles, was in der Grotte zu tun ist (Gruppe
  `Grotte`: Wasser, Kurbel, Gegner, Sammelsachen), wird nur gezeichnet, wenn die Kamera drinnen ist (`deep`, seit 26.12.2026) –
  vom Tor aus sieht man davon ohnehin nichts. In der Grotte kostet ein Bild höchstens 62.000 Dreiecke statt 126.000; am Tor
  höchstens 112.000 und 103 Zeichenaufrufe statt 128.000 und 137.
- **Dunkler Gang** (`Riff/GangDunkel`, `scenes/gameplay/world/cave_curtain.tscn`): Die ersten 9 m des Gangs gehören zum Fels, der
  immer gezeichnet wird; dahinter fehlen von weitem die Wände, und der Gang endete im Himmel (vorher verdeckte das der Wasserfall).
  Dort steht quer eine dunkle Fläche. Sie löst sich zwischen 20 m und 15,5 m Abstand auf – da sind die Wände dahinter schon da.
- **Wasserfall am Strand** (`berg_bauten.wasser`): schmal (4,2 m) und 5,6 m neben dem Tor, in der Kerbe der Felswand. Ein Teilen in
  zwei Stränge rechts und links des Tors ging nicht: Auf der anderen Seite des Tors steht Fels vor der Kante.
- **Kuppel über der Sprungmuschel** (`berg_grotte.muschel`, in `feld`): Die Decke ist dort ausgehöhlt, der Sprung reicht jetzt
  12,9 m hoch – 2,7 m über das Sprungbrett statt 1,6 m.
- **Wasser**: ein Kasten, schräg längs zum Eingangsgang gelegt (`berg_grotte.becken`), der 2 m hinter dem Eingangssims endet – so
  steht bei Flut kein Wasser im Gang zum Strand.
- **Kamera**: am Tor ein fester Blick leicht nach unten (`Riff/MundKamera`); in der Grotte ist die Kamera frei.
- **Riff**: ebene Felsplatte (`berg_weg`, Klotz „Riff“ mit `eben`), Plankensteg, acht Pfähle mit Wimpeln (`berg_hafen.riff`).
- Stationen: `tools/levelgen/berg/zone_grotte.py` (Gruppen `Grotte`, `Riff` – auch der Strand vor dem Tor und der Gang – und `GrottenLicht`). Texte: `kb_schild_grotte`, `kb_schild_lager`,
  `kb_schild_riff`, `kb_boss_intro_1–3`, `kb_boss_outro_1–2` – der Boss spricht jetzt von Otter und Papagei.

Prüfung: `tools/tests/berg_grotte_check.tscn` (31 Prüfungen, alle bestanden) – mit der echten Steuerung: vom Strand durchs Tor
zum Sims gelaufen, Kurbel gedreht (Flut kommt, Flut geht, Restzeit angezeigt und getickt, Griff zurückgelaufen), zu allen drei Simsen geschwommen, durch den überfluteten Gang
ins Lager getaucht, Truhe geöffnet, bei Ebbe hinunter, durch den Gang gelaufen, mit der Muschel zurück aufs Brett und hinaus an den
Strand; über den Steg aufs Riff gelaufen, Boss in drei Phasen besiegt. Einzelne Station: `… berg_grotte_check.tscn -- tauchen`.
Die Ramm-Faust schaltet der Test selbst frei (im Spiel kommt sie von Bruno, Station im Hafen-Test).

Noch offen in Zone 1: weitere Herausforderungen (der Entwurf nennt rund 30 je Gürtel – jetzt sind es 24 Stationen), mehr Gegner.

## Fliegen (26.12.2026)

Auftrag: „ähnlich wie in Yooka-Laylee soll es einen Flug-Skill geben, indem der Hauptcharakter den Vogelfreund an den Krallen packt
und dieser kräftig mit den Flügeln schlägt, sodass man jede Höhe erreicht, die man haben will.“

- **Steuerung:** In der Luft noch einmal Springen drücken und halten. Halten = steigen (7 m/s, pulsiert im Takt der Flügelschläge),
  loslassen = sinken (2,2 m/s), Stick = lenken (9 m/s). Ducken = loslassen und stampfen, Angriff = loslassen und picken; danach
  fängt Odette ihn mit Springen wieder. Am Boden setzt sie ihn sanft ab, im Wasser schwimmt er. Keine Höhengrenze, keine Zeitgrenze
  (`flight_time_limit = 0`). Alle Werte: `flight_*` in `MovementConfig`.
- **Figur:** Odette steigt aus dem Rucksack, wird doppelt so groß, packt Marlos Hände mit den Krallen und liegt nach vorn geneigt
  über ihm wie ein Greifvogel mit Beute; er hängt leicht zurückgelehnt darunter (`tools/blender/helden/clips_fly.py`). Vier
  Bewegungen seit dem Feinschliff vom 26.12.2026: `FlyStart` (sie schießt heraus, er reckt die Arme, der erste Schlag reißt ihn
  hoch), `Fly` (Steigen: kräftige Schläge), `FlyGlide` (Sinken: Flügel weit, sie segelt), `FlyLand` (er federt in die Hocke, sie
  schlüpft zurück).
- **Fluggefühl:** Marlo hängt wie ein Pendel unter Odette (Drehpunkt 1,45 m über seinen Füßen): Vorlage bis 12° nach dem Tempo,
  Schräglage bis 24° nach der Kurve (`flight_lean_deg`, `flight_bank_deg`, `flight_tilt_follow`). Beim Zupacken stieben Federn,
  jeder Abschlag drückt einen Windstoß nach unten und wirbelt dicht über dem Boden Staub auf (`src/visual/flight_fx.gd`, Signal
  `EventBus.flight_flap`). Das Nachschwingen des Rucksacks ist im Flug aus – Krallen und Hände bleiben beieinander.
- **Hinweis:** Auf `/flug/` erklärt eine Zeile die Steuerung, sobald die Figur nach dem Einstiegsflug der Kamera steuerbar ist.
  Dafür hat Odette im Spielmodell jetzt Bauch, Schwanzfedern und Beine – sie ruhen winzig klein im Rucksack (Knochen `od_low`,
  `od_leg_r/l`) und kommen nur beim Fliegen heraus. Mehr dazu in `docs/FIGUREN_STAND.md`.
- **Spiel:** Zustand `Flight` (`src/player/states/flight.gd`), Fähigkeit `flight`. Ist sie freigeschaltet, ersetzt der Flug das
  Flattern. Die Kamera steigt mit und rückt 3 m weiter weg. Flügelschlag-Geräusch `flap`.
- **Wo:** Die Fähigkeit ist im Spiel **noch nirgends zu verdienen**. Zum Ausprobieren gibt es die Seite `/flug/`: der Berg mit
  geschenktem Flug (`GameState.gifts`, kommt nicht in den Speicherstand).
- Prüfung: `tools/tests/flug_check.tscn` (16 Prüfungen, alle bestanden): ohne Fähigkeit bleibt es beim Flattern; mit ihr 20 m in
  3,4 s gestiegen, gelenkt (Pendel 12° nach vorn, 14° Schräglage in der Kurve), 106 m über dem Start nach 16 s, gesunken im
  Gleitflug, gepickt, wieder gefangen, gestampft, sanft abgesetzt (`FlyLand`), danach steht die Figur wieder gerade.

## Fehlersuche, Grafik-Stufen und erste Füllung (26.12.2026)

Auftrag: „Fliegen funktioniert nun wunderbar. Wir müssen nun nur noch das Level von Fehlern bereinigen, auch was das Leveldesign
angeht, und das Level auffüllen. Wir streben PC, PS5 und Switch 2 an und nicht unbedingt Browser – der ist eingebaut, damit wir
schnell und überall testen können. Die Grafikeinstellungen kann man ja wie in Yooka-Laylee vorab in den Einstellungen ändern.“

**Wie gesucht wurde** (er hat keine einzelnen Fehler genannt):

- `tools/tests/berg_fest_check` vergleicht je Meter, was man sieht, mit dem, worauf man steht (Strahlen von oben durch alle
  sichtbaren Netze und alle Stoßflächen; braucht einen echten Renderer: `--rendering-driver opengl3` oder `vulkan`).
- Rundflug: je Schulter acht Bilder von außen (`/tmp`-Liste, 56 Bilder), von mir einzeln angesehen.

**Gefunden und behoben:**

| Fehler | Ursache | Behebung |
| --- | --- | --- |
| Man fiel durch Dächer, Baumhäuser, Mühlen, den Leuchtturm, die Gipfeluhr (445 m² ohne Stoßfläche) | Nur einzeln markierte Bauteile waren fest – mit dem Flug kommt man überallhin | Alles Massive ist von selbst fest (`Build.auto`, `dinge.massiv`); Rest 58 m², davon drehende Teile (Mühlenflügel, Wandräder) und Palmkronen mit Absicht |
| Grüne „Glaswände“ neben den Scharten | Die Grasdecke stand an den Stufen der Scharten senkrecht | Kein Gras, wo die Oberkante steiler als 45° ist |
| Scharten waren Gruben (21 Stück, 5–16 m tief) | Beide Seiten Felsstufen | Jede hat auf der breiteren Seite eine Rampe mit 30° (`Stufe.rampe`); Test `berg_scharten`: aus allen 21 führt ein begehbarer Weg |
| Rand des Meers aus der Höhe sichtbar | Meer nur 1,8 km breit, Kamera sah 600 m weit | Meer bis 6,4 km, Sichtweite 3,2 km, Himmel unter dem Horizont in der Farbe des fernen Meers |
| In einer Wolke war das Bild eine einzige Fläche | Wolken sind feste Körper | Sie lösen sich im Punktraster auf, wenn die Kamera näher als 34 m kommt |
| Man konnte endlos aufs Meer hinaus und nach oben fliegen | keine Grenze | Ab 270 m von der Mitte und über 460 m drückt der Wind zurück, Odette sagt Bescheid (`LevelInfo.flight_radius`, `flight_ceiling`) |
| Aufzug war eine weiße Scheibe an Haarlinien | Platzhalter | Korb aus Holz und Messing mit Kessel, Zahnkranz und zwei Laternen (`berg_bauten.aufzug`), kräftigere Schienen |
| Zahnrad für die Wichtel der Bucht | Ziel zählte alle Wichtel der Welt | `CollectGoal.members`: genau die fünf der Bucht |

**Grafik-Stufen** (Ziel PC, PS5, Switch 2; Browser = Testfenster): Autoload `Graphics`, vier Stufen in `resources/graphics/`.
Menü mit Esc, P oder Start (am Handy Knopf „Menü“ oben): Stufe, 3D-Auflösung, Bildrate; „Übernehmen“ lädt das Level neu.

| Stufe | Modelle | Pflanzen | ausgearbeitet bis | Schatten | Dreiecke im Browser-Renderer (Beispiel) |
| --- | --- | --- | --- | --- | --- |
| Sparsam (Standard im Browser) | ausgedünnt | 9.200 | 60 m | einfach | 90.000–113.000 |
| Mittel | ausgedünnt | 24.900 | 96 m | einfach, Laternenlicht | 145.000–158.000 |
| Hoch (Standard am PC) | voll | 67.300 | 260 m | weich | 1,0–1,2 Mio. |
| Ultra | voll | 67.300 | 416 m | weich | nicht gemessen |

Das Budget (120.000 Dreiecke, 120 Zeichenaufrufe) gilt nur für Sparsam. Test: `grafik_check` (7 Prüfungen).
**Im Browser gibt es nur Sparsam und Mittel:** Die vollen Modelle sind nicht im Web-Paket (es läge sonst über den 100 MB, die GitHub
je Datei erlaubt). Hoch und Ultra sind im Browser-Renderer nur lokal gemessen (Tabelle), nicht auf der Testseite wählbar.

**Erste Füllung der Schultern** (`tools/levelgen/berg/zone_schultern.py`, Gruppen `Schulter0`–`Schulter5`): Vorher lag über der Bucht
nichts außer dem Hauptweg. Jetzt je Schulter Schraubenspuren rundherum (238 Schrauben), Schraubwichtel (23; alle einer Schulter =
Zahnrad am Ankunftsplatz des Wegs, sechs Zahnräder), Rostkäfer-Nester (9, Lohn Honig), Kisten (14 Stapel), Schmetterlinge; in den
Scharten Sprungpilze an der Felsstufe mit Schraubensäule und Honig oder Ölkanne oben auf der Kante (10). Die Welt hat jetzt 13
Zahnräder, 28 Wichtel und 532 Schrauben. Stationen blenden sich ab 50 m aus (`FarHide`).
`berg_fuell_check` prüft alle 339 Orte (auf dem Boden, nichts im Weg), die Wichtel-Kette und einen Sprungpilz mit der echten
Steuerung; 35 Orte fielen dabei durch (im Fels, in der Luft über einer Kante) und stehen in `fuell_aus.json`.
**Das ist Füllung aus dem Baukasten, keine der rund 30 eigenen Herausforderungen je Gürtel aus dem Entwurf** – die kommen mit K3–K8.

## Gemessen

| Was | Wert |
| --- | --- |
| Lauftest Steg → Gipfel (echte Steuerung) | 321 s, 0 Hänger, 117 von 117 Schrauben |
| Boden unter dem Weg | 879 Punkte, 0 auffällig |
| Aufzüge | 7 von 7: mitgefahren und oben ausgestiegen |
| Stufe Sparsam (Browser/Handy), 211 Kamerastandorte (Weg, Zone 1, Grotte, Tor, Riff, Strand mit Blick nach oben, Rundflug um alle Schultern, Stationen der Füllung) | höchstens **119.829** Dreiecke und **113** Zeichenaufrufe (Budget 120.000 / 120), im Mittel 87.900 / 63. **Knapp:** Der engste Standort (Schulter 2 beim Aufzug) schwankt je nach Stand der Aufzüge und Käfer um einige Tausend. Nahe Sektoren dafür nur noch bis 60 m ausgearbeitet, sparsamer Aufzugkorb (250 statt 1.100 Dreiecke) |
| PC (Forward+), sechs Ansichten | 2,1–3,3 Mio. Dreiecke, 245–333 Zeichenaufrufe – **nicht auf echter Grafikkarte gemessen** |
| Modelle | Gelände PC 1,97 Mio. Dreiecke, sparsam 237.000, Fernform 30.200, Lauffläche 371.000 |
| Spielfigur sparsam | 72.400 Dreiecke (vorher 68.100: Odettes Unterleib für den Flug) |
| Web-Paket | `index.pck` 79 MB, `docs/` 179 MB |

Die Messungen im Browser-Renderer zählen die Umgebung ohne Figur.

**Berichtigung vom 26.12.2026 (Feinschliff):** Die Zahl 117.465 / 98 aus Teil B war zu günstig gemessen. Das Messwerkzeug wartete
nach dem Umsetzen der Kamera nur vier Bilder; die Nah/Fern-Umschalter arbeiten aber im Takt von 0,2–0,25 s und hatten oft noch
nicht umgeschaltet. `grafik_views` wartet jetzt 0,6 s. Richtig gemessen lag der veröffentlichte Stand von Teil B an vier Stellen
über dem Budget: am Tor der Grotte bei 128.100 Dreiecken und 137 Zeichenaufrufen, an einem Strand-Standort bei 120.200. Behoben:
Inhalt der Grotte erst von drinnen (siehe „Sichtbarkeit“), nahe Sektoren bis 64 m statt 68 m.
Neu gemessen am 26.12.2026: Standorte am Strand mit ganz nach oben geschwenkter Kamera (10°, weiter geht sie nicht). Vor dem Wasserfall
lagen sie bei 125.000–131.000 – auch ohne die Grotte, das war vorher nur nie gemessen. Deshalb zeigt die sparsame Fassung nahe
Sektoren jetzt bis 64 m ausgearbeitet statt bis 78 m (`distance_simple`; erst 68 m, nach der Berichtigung 64 m).

## Dateien

| Datei | Aufgabe |
| --- | --- |
| `tools/blender/berg/berg_form.py` | Form: Stufen, Umrisse, Anbauten, freie Felsen, Strand |
| `tools/blender/berg/berg_weg.py` | Hauptweg, Balkone, Aufzüge, Becken, Scharten, Gipfelplatz – alles aus Zufall mit festem Startwert |
| `tools/blender/berg/berg_fels.py` | Skulptur: Abstandsfelder → Netze je Gürtel und Sektor, Lauffläche, Fernform |
| `tools/blender/berg/berg_boden.py` | Strand, Meer, Lauffläche am Boden |
| `tools/blender/berg/berg_bauten.py` | Erkennungs-Bauteile (PC und sparsam) |
| `tools/blender/berg/berg_streuung.py` | Bewuchs auf den Grasdecken |
| `tools/blender/berg/build_berg.py` | baut alles nach `assets/models/berg/` |
| `tools/blender/berg/berg_orte.py`, `berg_hafen.py` | Orte und Bauteile der Zone 1 (Hafen, Leuchtturm, Wrack, Schraubwichtel) |
| `tools/levelgen/berg/zone_hafen.py` | Stationen der Zone 1, Teil A |
| `tools/blender/berg/berg_grotte.py`, `berg_grotte_bau.py` | Gezeitengrotte: Hohlräume als Abstandsfeld, Wasserkasten, Laternen; Einbauten |
| `tools/levelgen/berg/zone_grotte.py` | Stationen der Zone 1, Teil B (Grotte und Riff) |
| `src/world/interior_cull.gd`, `pc_light.gd` | Innenraum: Außenwelt und Inhalt je nach Ort der Kamera ausblenden; Laternenlicht nur am PC |
| `tools/blender/berg/berg_pruef.py` | prüft Weg und Aufzüge am Entwurf, ohne zu bauen |
| `tools/levelgen/berg/gen_berg.py`, `berg_look.py` | erzeugen `scenes/levels/berg.tscn` |
| `src/world/zone_lod.gd` | nahe Sektoren ausgearbeitet, ferne als Fernform (PC 260 m, Browser 78 m) |
| `assets/shaders/far_terrain.gdshader` | Fernform in den Farben der Fels- und Grastextur |

```
python3 tools/blender/berg/berg_pruef.py     # Entwurf prüfen (40 s)
python3 tools/blender/berg/build_berg.py     # Gelände, Bauten, Bewuchs (2,5 Minuten); „bauten“ allein: 10 s
                                             # mit Gürtel-Nummern („gelaende 0“) nur zum Ansehen: Fernform, Lauffläche, Bewuchs bleiben dann alt
python3 tools/levelgen/berg/gen_berg.py      # Szene und tools/tests/berg_weg.txt
godot --headless --path . --import
godot --headless --fixed-fps 60 --path . res://tools/tests/berg_lauf.tscn      # Steg → Gipfel
godot --headless --fixed-fps 60 --path . res://tools/tests/berg_aufzug.tscn    # alle Aufzüge
godot --headless --path . res://tools/tests/berg_boden.tscn                    # Boden unter dem Weg
godot --headless --fixed-fps 60 --path . res://tools/tests/berg_hafen_check.tscn   # Zone 1 Teil A, jede Station
godot --headless --fixed-fps 60 --path . res://tools/tests/berg_grotte_check.tscn  # Zone 1 Teil B: Grotte und Riff
godot --headless --fixed-fps 60 --path . res://tools/tests/flug_check.tscn         # Flug-Skill (Trainingsplatz)
```

`berg.tscn` wird vollständig erzeugt – nicht von Hand ändern, sondern im Generator.

## Was dabei sonst geändert wurde

- **Kantenhilfe auch beim Laufen** (`src/player/ledge_assist.gd`, `player.gd`): Absätze bis 0,4 m steigt die Figur jetzt auch am Boden
  hinauf, statt davor stehen zu bleiben. Vorher galt das nur im Sprung. Gilt für alle Level.
- **Web-Build** (`build_web.sh`): Die Unterseiten enthalten nur noch eine kleine `index.html` mit `<base href="../">` und laden das
  Spiel aus dem Hauptordner. `docs/` schrumpft von 792 MB auf 177 MB (GitHub Pages erlaubt 1 GB).
- **Fels-Shader** (`cliff_rock.gdshader`): große Helligkeitsflecken, Felder mit größeren Steinen, dunkle Fugen zwischen Gesteinsbändern –
  alles abschaltbar und in den anderen Leveln aus.

- **Nahe Sektoren in der sparsamen Fassung bis 64 m** statt 78 m (siehe „Gemessen“).
- **Kurbel** (`src/puzzles/crank.gd`): läuft sichtbar ab; mit `show_timer` steht die Restzeit am Bildschirm und tickt zum Schluss.
  Gilt für die Gezeiten-Kurbel (75 s) und die Leuchtturm-Kurbel (36 s).
- **`grafik_views`** wartet vor jeder Messung 0,6 s (siehe Berichtigung unter „Gemessen“).
- **`build_berg.py` mit Gürtel-Nummern** schreibt Fernform, Lauffläche und Bewuchs nicht mehr (vorher überschrieb ein Teil-Lauf sie
  mit einem Bruchteil – so geschehen am 26.12.2026, vor dem Veröffentlichen bemerkt und ganz neu gebaut).
- **`m1_check`** brach mit einem Skriptfehler ab – auch im Stand des letzten Commits: Der Test fasste eine Schraube an, die schon mit
  eingesammelt und weg war. Der Test prüft das jetzt; 23 von 23.
- `tools/tests/grafik_views` kann Knoten ausblenden (`ohne=Bewuchs,…`), um zu messen, was sie kosten.

## Offen

- **Wann bekommt man den Flug?** Nicht entschieden. Frei von Anfang an hebelt er jeden Aufstieg und fast jede Station aus.
- **Flug, was fehlt:** Über das Meer hinaus gibt es keine Grenze außer dem Rand der Welt; mit Flug lässt sich Rostzange einfach von
  oben stampfen. Zupacken, Gleiten und Absetzen sind nur im Software-Renderer und im Browser-Test angesehen, nicht auf einem Handy.
- **Grotte:** Das Bild am PC (Schatten, Laternenlicht) ist nur im Software-Renderer angesehen. Die dunkle Fläche im Gang löst sich
  mit einem Punktraster auf, nicht weich. Kommt man schräg von der Seite ans Tor, schalten Wände und Einbauten 13 m vor dem Tor
  ein – im dunklen Gang kaum zu sehen, aber nicht gemessen. Der Inhalt der Grotte erscheint erst, wenn die Kamera im Gang ist.
- **Ego-Blick** kann am Fuß einer Wand steiler nach oben schauen als die normale Kamera – dafür ist das Budget nicht gemessen.

- **Fehlersuche, was bleibt:** Mühlenflügel, Wandräder und Palmkronen sind nicht fest (drehen sich oder sollen es nicht sein);
  Laub der Riesenbäume ist nicht fest; fünf kleine Stellen an Bauten (3–8 m²) ohne Stoßfläche. Die Prüfung arbeitet von oben –
  senkrechte Wände ohne Stoßfläche findet sie nicht. PS5 und Switch 2: Godot hat dafür keine eigenen Exportvorlagen; man braucht
  die Freigabe der Hersteller und Vorlagen eines Portierers (Stand Dez. 2026: W4 Games hat seine an die Godot Foundation gegeben,
  kostenlos geplant ab 2027; für Switch noch in Klärung).
- **Füllung:** Auf den schmalen Schultern 4–6 stehen nur drei Wichtel und ein Nest. Käfer, Kisten und Pilze sind dieselben wie in
  der Bucht – noch keine eigenen Gegner oder Bauten je Gürtel.
- **PC-Leistung:** 2–3 Mio. Dreiecke je Ansicht sind ungemessen. Stellschraube: `distance_pc` in `ZoneLod`.
- **Boden im Bergwerk-Gürtel** wirkt aus der Nähe verwaschen (Felstextur zu groß für Laufflächen).
- **Stegbohlen** leuchten im Browser-Renderer orange.
- **Aufzug:** Platzhalter-Scheibe; wer unter der absetzenden Plattform steht, wird nicht weggeschoben.
- Sieben ältere Prüfungen schlugen am 26.12.2026 vor Teil B fehl, auch ohne die Änderungen des Tages (danach nicht erneut gelaufen): `m0_check` (Schleuse bei Flut, Werkstatt, 4 Zahnräder),
  `kk2a_check` (Ranken zum Gipfel), `kk2b_check` (Bröckeltritte Terrasse 4), `kk2c_check` (Bröckelplatten, Seequerung). Sie betreffen die
  Moorprobe und die alte Welt 1, nicht den Berg. Ursache noch nicht gesucht.
- Helden-Modell für das Handy-Budget ist weiter offen.
- **Alte Texte nennen die Helden noch Rusty und Pip** (80 Zeilen in `data/dialogues.csv`, Sprecher „Pip“). Die neuen Zeilen der Bucht
  sagen Marlo und Odette. Pips Ton („Tschiep!“) passt nicht zu Odette – die alten Zeilen müssen neu geschrieben werden.
- Entschieden am 26.12.2026: **Bruno ist Marlos Bruder** (`kb_bruno_1`: „Bruderherz“).

## Nächster Schritt

K3: Mühlenterrassen und Gezeitenhalle – eigene Stationen für den zweiten Gürtel (Wasser umleiten, auf Mühlenflügeln fahren; die Flügel
drehen sich schon, sind aber nicht fest). Annahme seit 26.12.2026, von ihm nicht widersprochen: Der Flug ist die Belohnung am Gipfel,
das Level muss ohne ihn spielbar sein.
