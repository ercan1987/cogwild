# Der Berg (Klapperklippen 3.0) – Stand

Entwurf und Reihenfolge: [`KLAPPERKLIPPEN_3.md`](KLAPPERKLIPPEN_3.md). Konzeptbilder: [`konzept/level/kk3/`](konzept/level/kk3/README.md).
Spielbar: <https://ercan1987.github.io/cogwild/berg/> (am PC: `godot --path . -- --berg`).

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

Noch **nicht** gebaut: Hallen im Berg, Untergrund, Aufzug im Inneren; Aufgaben, Gegner und Bewohner gibt es bisher nur in Zone 1.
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

Noch offen in Zone 1 (Teil B): Gezeitengrotten unter der Bucht, Kapitän Rostzange, mehr Gegner und weitere Herausforderungen
(der Entwurf nennt rund 30 je Gürtel – jetzt sind es 15 Stationen).

## Gemessen

| Was | Wert |
| --- | --- |
| Lauftest Steg → Gipfel (echte Steuerung) | 321 s, 0 Hänger, 117 von 117 Schrauben |
| Boden unter dem Weg | 879 Punkte, 0 auffällig |
| Aufzüge | 7 von 7: mitgefahren und oben ausgestiegen |
| Browser/Handy, 103 Kamerastandorte entlang des Wegs | höchstens **118.587** Dreiecke und **103** Zeichenaufrufe (Budget 120.000 / 120), im Mittel 88.900 / 49 |
| PC (Forward+), sechs Ansichten | 2,1–3,3 Mio. Dreiecke, 245–333 Zeichenaufrufe – **nicht auf echter Grafikkarte gemessen** |
| Modelle | Gelände PC 1,93 Mio. Dreiecke, sparsam 233.000, Fernform 29.500, Lauffläche 364.000 |
| Web-Paket | `index.pck` 74 MB (vorher 62 MB) |

Die Messungen im Browser-Renderer zählen die Umgebung ohne Figur. Der knappste Standort liegt 1.400 Dreiecke unter dem Budget.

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
| `tools/levelgen/berg/zone_hafen.py` | Stationen der Zone 1 |
| `tools/blender/berg/berg_pruef.py` | prüft Weg und Aufzüge am Entwurf, ohne zu bauen |
| `tools/levelgen/berg/gen_berg.py`, `berg_look.py` | erzeugen `scenes/levels/berg.tscn` |
| `src/world/zone_lod.gd` | nahe Sektoren ausgearbeitet, ferne als Fernform (PC 260 m, Browser 78 m) |
| `assets/shaders/far_terrain.gdshader` | Fernform in den Farben der Fels- und Grastextur |

```
python3 tools/blender/berg/berg_pruef.py     # Entwurf prüfen (40 s)
python3 tools/blender/berg/build_berg.py     # Gelände, Bauten, Bewuchs (2 Minuten); „bauten“ allein: 10 s
python3 tools/levelgen/berg/gen_berg.py      # Szene und tools/tests/berg_weg.txt
godot --headless --path . --import
godot --headless --fixed-fps 60 --path . res://tools/tests/berg_lauf.tscn      # Steg → Gipfel
godot --headless --fixed-fps 60 --path . res://tools/tests/berg_aufzug.tscn    # alle Aufzüge
godot --headless --path . res://tools/tests/berg_boden.tscn                    # Boden unter dem Weg
godot --headless --fixed-fps 60 --path . res://tools/tests/berg_hafen_check.tscn   # Zone 1, jede Station
```

`berg.tscn` wird vollständig erzeugt – nicht von Hand ändern, sondern im Generator.

## Was dabei sonst geändert wurde

- **Kantenhilfe auch beim Laufen** (`src/player/ledge_assist.gd`, `player.gd`): Absätze bis 0,4 m steigt die Figur jetzt auch am Boden
  hinauf, statt davor stehen zu bleiben. Vorher galt das nur im Sprung. Gilt für alle Level.
- **Web-Build** (`build_web.sh`): Die Unterseiten enthalten nur noch eine kleine `index.html` mit `<base href="../">` und laden das
  Spiel aus dem Hauptordner. `docs/` schrumpft von 792 MB auf 177 MB (GitHub Pages erlaubt 1 GB).
- **Fels-Shader** (`cliff_rock.gdshader`): große Helligkeitsflecken, Felder mit größeren Steinen, dunkle Fugen zwischen Gesteinsbändern –
  alles abschaltbar und in den anderen Leveln aus.

## Offen

- **Scharten sind Gruben:** Wer in einen tiefer liegenden Abschnitt einer Schulter springt (5–16 m), kommt nur über die Kante nach
  unten wieder heraus. Hauptweg und Aufzüge führen nicht hinein. Jede bekommt beim Ausbau ihrer Zone einen Aufstieg.
- **PC-Leistung:** 2–3 Mio. Dreiecke je Ansicht sind ungemessen. Stellschraube: `distance_pc` in `ZoneLod`.
- **Boden im Bergwerk-Gürtel** wirkt aus der Nähe verwaschen (Felstextur zu groß für Laufflächen).
- **Stegbohlen** leuchten im Browser-Renderer orange.
- **Aufzug:** Platzhalter-Scheibe; wer unter der absetzenden Plattform steht, wird nicht weggeschoben.
- Sieben ältere Prüfungen schlagen fehl – auch ohne die Änderungen von heute: `m0_check` (Schleuse bei Flut, Werkstatt, 4 Zahnräder),
  `kk2a_check` (Ranken zum Gipfel), `kk2b_check` (Bröckeltritte Terrasse 4), `kk2c_check` (Bröckelplatten, Seequerung). Sie betreffen die
  Moorprobe und die alte Welt 1, nicht den Berg. Ursache noch nicht gesucht.
- Helden-Modell für das Handy-Budget ist weiter offen.
- **Alte Texte nennen die Helden noch Rusty und Pip** (80 Zeilen in `data/dialogues.csv`, Sprecher „Pip“). Die neuen Zeilen der Bucht
  sagen Marlo und Odette. Pips Ton („Tschiep!“) passt nicht zu Odette – die alten Zeilen müssen neu geschrieben werden.
- Bruno nennt Marlo in den neuen Zeilen „alter Freund“; in den alten war er Rustys großer Bruder. Wer Bruno jetzt ist, ist nicht entschieden.

## Nächster Schritt

K2 Teil B: Gezeitengrotten unter der Bucht (dafür müssen Höhlen in den Berg – das Skulptur-Verfahren kann bisher nur Festes) und
Kapitän Rostzange. Danach K3: Mühlenterrassen und Gezeitenhalle.
