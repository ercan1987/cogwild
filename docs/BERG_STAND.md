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

Die Grotte liegt im Fuß des Bergs hinter dem untersten Wasserfall (Strand bei 80°, zwei Laternen und ein Schild zeigen die Stelle).
Sie hat zwei Zustände: **Ebbe** (trockener Felsboden auf 3,2 m) und **Flut** (Wasser auf 9,6 m, knapp unter den Simsen auf 10,1 m).

| Station | Wo | Was man tut | Lohn |
| --- | --- | --- | --- |
| Eingang | Strand → Gang hinter dem Wasserfall | durch den Wasserfall, am Holztor vorbei 15 m hinauf zum Eingangssims | 4 Schrauben |
| Gezeiten-Kurbel | Eingangssims | mit der Ramm-Faust aufziehen: Die Flut steigt in 5 s und bleibt, solange die Kurbel abläuft (75 s) | – |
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
  der Grotte, werden die Gürtel 2–7, die Fernform, der Bewuchs, Laub und Wolken ausgeblendet; ist sie weiter als 12 m vom Tor weg,
  der Inhalt der Grotte samt ihren Wänden. In der Grotte kostet ein Bild damit höchstens 62.000 Dreiecke statt 126.000.
- **Wasser**: ein Kasten, schräg längs zum Eingangsgang gelegt (`berg_grotte.becken`), der 2 m hinter dem Eingangssims endet – so
  steht bei Flut kein Wasser im Gang zum Strand.
- **Kamera**: am Tor ein fester Blick leicht nach unten (`Riff/MundKamera`); in der Grotte ist die Kamera frei.
- **Riff**: ebene Felsplatte (`berg_weg`, Klotz „Riff“ mit `eben`), Plankensteg, acht Pfähle mit Wimpeln (`berg_hafen.riff`).
- Stationen: `tools/levelgen/berg/zone_grotte.py` (Gruppen `Grotte` und `Riff`). Texte: `kb_schild_grotte`, `kb_schild_lager`,
  `kb_schild_riff`, `kb_boss_intro_1–3`, `kb_boss_outro_1–2` – der Boss spricht jetzt von Otter und Papagei.

Prüfung: `tools/tests/berg_grotte_check.tscn` (28 Prüfungen, alle bestanden) – mit der echten Steuerung: vom Strand durch den
Wasserfall zum Sims gelaufen, Kurbel gedreht (Flut kommt, Flut geht), zu allen drei Simsen geschwommen, durch den überfluteten Gang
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
  über ihm wie ein Greifvogel mit Beute; er hängt leicht zurückgelehnt darunter (Animation `Fly`, `tools/blender/helden/clips_fly.py`).
  Dafür hat Odette im Spielmodell jetzt Bauch, Schwanzfedern und Beine – sie ruhen winzig klein im Rucksack (Knochen `od_low`,
  `od_leg_r/l`) und kommen nur beim Fliegen heraus. Mehr dazu in `docs/FIGUREN_STAND.md`.
- **Spiel:** Zustand `Flight` (`src/player/states/flight.gd`), Fähigkeit `flight`. Ist sie freigeschaltet, ersetzt der Flug das
  Flattern. Die Kamera steigt mit und rückt 3 m weiter weg. Flügelschlag-Geräusch `flap`.
- **Wo:** Die Fähigkeit ist im Spiel **noch nirgends zu verdienen**. Zum Ausprobieren gibt es die Seite `/flug/`: der Berg mit
  geschenktem Flug (`GameState.gifts`, kommt nicht in den Speicherstand).
- Prüfung: `tools/tests/flug_check.tscn` (13 Prüfungen, alle bestanden): ohne Fähigkeit bleibt es beim Flattern; mit ihr 20 m in
  3,4 s gestiegen, gelenkt, 97 m über dem Start nach 16 s, gesunken, gepickt, wieder gefangen, gestampft, sanft abgesetzt.

## Gemessen

| Was | Wert |
| --- | --- |
| Lauftest Steg → Gipfel (echte Steuerung) | 321 s, 0 Hänger, 117 von 117 Schrauben |
| Boden unter dem Weg | 879 Punkte, 0 auffällig |
| Aufzüge | 7 von 7: mitgefahren und oben ausgestiegen |
| Browser/Handy, 124 Kamerastandorte (Weg, Zone 1, Grotte, Riff, Strand mit Blick nach oben) | höchstens **117.465** Dreiecke und **98** Zeichenaufrufe (Budget 120.000 / 120), im Mittel 84.000 / 54; in der Grotte höchstens 61.900 / 61 |
| PC (Forward+), sechs Ansichten | 2,1–3,3 Mio. Dreiecke, 245–333 Zeichenaufrufe – **nicht auf echter Grafikkarte gemessen** |
| Modelle | Gelände PC 1,97 Mio. Dreiecke, sparsam 237.000, Fernform 30.200, Lauffläche 371.000 |
| Spielfigur sparsam | 72.400 Dreiecke (vorher 68.100: Odettes Unterleib für den Flug) |
| Web-Paket | `index.pck` 79 MB, `docs/` 179 MB |

Die Messungen im Browser-Renderer zählen die Umgebung ohne Figur. Der knappste Standort liegt 2.500 Dreiecke unter dem Budget.
Neu gemessen am 26.12.2026: Standorte am Strand mit ganz nach oben geschwenkter Kamera (10°, weiter geht sie nicht). Vor dem Wasserfall
lagen sie bei 125.000–131.000 – auch ohne die Grotte, das war vorher nur nie gemessen. Deshalb zeigt die sparsame Fassung nahe
Sektoren jetzt bis 68 m ausgearbeitet statt bis 78 m (`distance_simple`); damit liegen alle bei höchstens 113.700.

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

- **Nahe Sektoren in der sparsamen Fassung bis 68 m** statt 78 m (siehe „Gemessen“).
- **`build_berg.py` mit Gürtel-Nummern** schreibt Fernform, Lauffläche und Bewuchs nicht mehr (vorher überschrieb ein Teil-Lauf sie
  mit einem Bruchteil – so geschehen am 26.12.2026, vor dem Veröffentlichen bemerkt und ganz neu gebaut).
- **`m1_check`** brach mit einem Skriptfehler ab – auch im Stand des letzten Commits: Der Test fasste eine Schraube an, die schon mit
  eingesammelt und weg war. Der Test prüft das jetzt; 23 von 23.
- `tools/tests/grafik_views` kann Knoten ausblenden (`ohne=Bewuchs,…`), um zu messen, was sie kosten.

## Offen

- **Wann bekommt man den Flug?** Nicht entschieden. Frei von Anfang an hebelt er jeden Aufstieg und fast jede Station aus.
- **Flug, was fehlt:** keine eigene Bewegung fürs Zupacken und Absetzen (es wird überblendet); beim Flug durch den Wasserfall und über
  das Meer hinaus gibt es keine Grenze außer dem Rand der Welt; das Nachschwingen des Rucksacks kann Krallen und Hände um ein paar
  Zentimeter gegeneinander verschieben; mit Flug lässt sich Rostzange einfach von oben stampfen.
- **Grotte:** Der Wasserfall verdeckt den Eingang ganz – nur Schild und Laternen zeigen ihn. Fährt die Kamera durch den Wasserfall,
  ist das Bild einen Moment weiß. Das Bild der Grotte am PC (Schatten, Laternenlicht) ist nur im Software-Renderer angesehen.
  Von der Sprungmuschel aufs Brett bleiben 1,6 m Luft (die Decke begrenzt den Sprung auf 11,8 m).
- **Ego-Blick** kann am Fuß einer Wand steiler nach oben schauen als die normale Kamera – dafür ist das Budget nicht gemessen.

- **Scharten sind Gruben:** Wer in einen tiefer liegenden Abschnitt einer Schulter springt (5–16 m), kommt nur über die Kante nach
  unten wieder heraus. Hauptweg und Aufzüge führen nicht hinein. Jede bekommt beim Ausbau ihrer Zone einen Aufstieg.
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

K3: Mühlenterrassen und Gezeitenhalle. Die Halle ist ein großer Innenraum: Das Verfahren der Grotte (Abstandsfeld, eigenes Netz für
die Wände, `InteriorCull`) ist dafür da. Vorher klären: wann der Flug freigeschaltet wird.
