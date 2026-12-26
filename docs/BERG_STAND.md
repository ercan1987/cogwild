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

Noch **nicht** gebaut: Hallen im Berg, Untergrund, Aufgaben, Gegner, Bewohner, die neuen Sammelsachen, Aufzug im Inneren. Das folgt
Zone für Zone (K2–K9).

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

## Nächster Schritt

K2: Ankunftsbucht und Muschelhafen mit Gezeitengrotten – erste Zone vollständig mit Aufgaben, Bewohnern und Sammelsachen.
