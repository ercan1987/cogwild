# Level-Grafik – aktueller Stand (25.12.2026)

Zu Beginn eines Chats zur Level-Grafik zuerst lesen. Figuren: `docs/FIGUREN_STAND.md`.

**Auftrag**
- 25.12.2026, nach den Animationen: „Danach müssen wir uns um die Level-Grafik kümmern.“
- Ziel seit dem Wechsel des Grafikstils: sehr ähnlich zu New Super Lucky's Tale, im Stil des Blatts „The Moor Explorers“ (`docs/konzept/stil_otter_moor_entdecker.png`). PC steht im Vordergrund, Browser und Handy sind die vereinfachte Fassung.

**Entschieden (25.12.2026, per Auswahlkarte)**
- Einstieg: erst 2D-Konzeptbilder der Umgebung, dann 3D – dieselbe Reihenfolge wie bei den Figuren.
- Erste Umgebung: Klapperklippen (Welt 1).

**Bestandsaufnahme (Welt 1 in der PC-Fassung, Bild `docs/konzept/level/welt1_heute_pc.jpg`)**
- Formen: kantige Blöcke, gebaut für den früheren N64-Look mit höchstens 60.000 Dreiecken im Bild (Generatoren `tools/blender/build_island.py`, `island_mesh.py`, `kit_terrain.py`, `kit_props.py`, `build_landmarks*.py`).
- Flächen: nur Farbe je Eckpunkt mit `assets/shaders/vertex_toon.gdshader`, keine Texturen; Sand und Gras verlaufen verwaschen ineinander.
- Bewuchs: kein Gras, kaum Büsche, Palmen aus Brettern.
- Licht: blass, grauer Himmel, kein Dunst, keine Tiefe.
- Marlo und Odette (Fell, Stoff, weiches Licht) passen nicht mehr in diese Welt.
- Nebenbefund: Die Figur braucht am PC mit allen Fellschichten rund 5 Millionen Dreiecke im Bild (gemessen mit `tools/tests/kk_views.tscn`). Das gehört mit ins Budget, wenn die Welt dichter wird.

**Konzeptbilder Klapperklippen (25.12.2026, mit Canva erzeugt, Titelbild `MAHemRbK5iI` als Stilvorlage)**
- A „Heller Bilderbuch-Tag“: Mittagssonne, klare satte Farben, türkises Wasser – Canva-Bild `MAHesr5oO7k`, `docs/konzept/level/klapperklippen_a.jpg`.
- B „Goldene Stunde“: tiefe Abendsonne, lange Schatten, Dunst, Laternen – Canva-Bild `MAHestCeKp0`, `docs/konzept/level/klapperklippen_b.jpg`.
- C „Uhrwerk-Klippen“: wie A, aber der Fels steckt voller Zahnräder, Gerüste, Rohre und Wasserräder – Canva-Bild `MAHesso9aRc`, `docs/konzept/level/klapperklippen_c.jpg`.
- Alle drei in einem Canva-Dokument: Design `DAHesgz_l6I`, https://canva.link/tk79iqwnwuaoewy
- Alle zeigen dieselben Orte des Levels (Ankunftsstrand mit Uhrwerk-Boot, Klapperfels mit Wendelpfad, Wasserfall und See, Riesenbaum mit Baumhaus, Windmühle, Muschelhafen mit Kran und Leuchtturm, schwebende Inseln mit Seil) aus Sicht der Spielkamera hinter Marlo.
- Die Bilder geben Stil und Stimmung vor, nicht den Grundriss: Wege, Sprungweiten und Rätsel der Level bleiben.

**Entschieden (25.12.2026): Vorlage A „Heller Bilderbuch-Tag“** („A bitte“).

**Grafikprobe (25.12.2026, zweite Fassung nach „Bitte alles, was fehlt, ergänzen“ – wartet auf seine Freigabe)**
- Szene `scenes/levels/grafikprobe.tscn`, rund 52 × 44 m Land. Marlo und Odette laufen und schwimmen darin.
- Orte: Ankunftsstrand mit Boot und Laterne; Landbrücke mit Steinplattenweg; zwei Grasterrassen mit Teich und Wasserfall; Hügel mit Windmühle (Flügel drehen sich); Felsnadel; Riesenbaum mit Baumhaus und Strickleiter; Hafensteg auf Pfählen mit Kran, Kisten, Fässern und festgemachtem Boot; Leuchtturm auf einem Felssockel an der Ostspitze; drei schwebende Inseln an Seilen über der Lagune; Felsturm mit drehenden Messingrädern, Ausguck und dem Wendelpfad; ferne Inseln.
- Weg: 99 m vom Strand über Landbrücke, Rampe, obere Terrasse und zweite Rampe auf den Absatz am Turm, dann im Uhrzeigersinn den Wendelpfad hinauf bis zur Turmspitze (19 m). Platten, Stufen, Geländer und schwebende Gold-Zahnräder folgen dem Weg.
- Aufruf: im Browser `/grafik/` (https://ercan1987.github.io/cogwild/grafik/), am PC mit dem Startargument `--grafik`. Die Seite heißt nicht „grafikprobe“, weil `boot.gd` bei „probe“ in der Adresse die Moorprobe startet.
- Bilder in `docs/konzept/level/`: `grafikprobe_vergleich.jpg` (Vorlage A über der PC-Fassung, gleicher Blick), `grafikprobe_pc.jpg`, `grafikprobe_orte.jpg`, `grafikprobe_browser.jpg`.
- An den Level-Dateien (`klapperklippen.tscn`, `kurbelhain.tscn`) wurde nichts geändert.

**So wird sie gebaut (alles aus Skripten, nichts von Hand)**
- `python3 tools/blender/umwelt/build_grafikprobe.py [gelaende] [pflanzen] [dinge]` schreibt nach `assets/models/grafikprobe/`: `gelaende.glb` / `gelaende_leicht.glb`, `pflanzen.glb` / `pflanzen_leicht.glb`, `streuung.glb` / `streuung_leicht.glb`, `dinge.glb`. Dauer: alles zusammen knapp eine Minute.
- `probe_plan.py`: Grundriss als Funktionen von (x, y) – Küste, Sand, Graskörper mit Höhen, beide Rampen, Wendelpfad (`spiral`, `spiral_line`), Weg, Turm, Teich und die Lage aller Orte (`MILL`, `TREE`, `JETTY_A/B`, `LIGHT`, `FLOATERS`). Wer einen Ort verschiebt, ändert ihn nur hier.
- `gelaende.py`: Fels (3D-Skulptur mit zurückgesetzter Wand) und eine eigene, überhängende Grasdecke, Sand, Wasser, Wegplatten, Brocken und die Lauffläche (`Boden-colonly`). `pflanzen.py`: 15 Pflanzen und Kiesel. `streuung.py`: wo was wächst; an den gebauten Orten bleibt es frei (`plan.places`). `dinge.py`: Boot, Laterne, Pfosten mit Seil, Geländer am Wendelpfad, Zahnräder, Hütte, Wasserfall, Teich, ferne Inseln. `orte.py`: Windmühle, Riesenbaum, Hafen, Leuchtturm, schwebende Inseln und ihre Stoß- und Laufflächen (`Stoss-colonly`). `texturen.py` und `himmel.py`: gemalte Kacheltexturen und das Wolkenband nach `assets/textures/umwelt/`.
- Masken stehen als Punktfarbe in den Netzen (Fels: Helligkeit, Moos, Nässe; Wasser: Tiefe und Ufernähe; Pflanzen: gemalte Farbe + Windstärke; Requisiten: Farbe + Metall). Dadurch läuft alles in beiden Renderern gleich, ohne Tiefenbild.
- Shader in `assets/shaders/`: `cliff_rock`, `grass_cap`, `beach_sand`, `shore_water`, `painted_sky`, `foliage`, `painted_prop`, `fall_band`. Der vorhandene `waterfall.gdshader` der Level bleibt, wie er ist.
- Skripte: `src/visual/renderer_model.gd` (volles oder sparsames Modell je Renderer), `src/visual/scatter.gd` (Bewuchs als MultiMesh aus den Streu-Punkten), `src/visual/spin_group.gd` (drehende Zahnräder und Mühlenflügel), `src/world/level_look.gd` (Licht der vereinfachten Fassung). `src/core/device_profile.gd` lässt Umgebungen mit dem Merkmal `fertiger_look` unangetastet.
- Prüfen: `tools/tests/grafik_views.tscn` (feste Ansichten als Bilder, zählt Dreiecke und Zeichenaufrufe; „vorlage“ = Blick des Konzeptbilds), `tools/tests/grafik_lauf.tscn` (steuert die Figur über die Eingabe den ganzen Weg entlang und meldet Hänger), `tools/tests/grafik_walk.tscn` (setzt die Figur an Stellen ab und meldet Höhe und Zustand).

**Gemessen (25.12.2026, zweite Fassung)**
- Lauftest: Die Figur läuft den ganzen Weg (99 m) in 14,0 s ohne Hänger bis auf die Turmspitze. Steg (Höhe 0,83), Felssockel des Leuchtturms (2,81) und schwebende Insel (7,30) tragen die Figur. Schwimmen im tiefen Wasser geht.
- PC (Forward+): 1,3 bis 2,3 Mio. Dreiecke im Bild ohne Figur, 62 bis 143 Zeichenaufrufe; mit Figur 7,1 Mio. (das Fell). Bildrate nicht gemessen: hier gibt es keine Grafikkarte.
- Browser/Handy (Kompatibilität): 113.000 bis 122.000 Dreiecke im Bild ohne Figur, 37 bis 67 Zeichenaufrufe; mit Figur 288.000 und 102 Aufrufe (der Unterschied von rund 165.000 geht fast ganz auf die Figur und ihren Schatten). Das Budget aus `CLAUDE.md` (60.000 Dreiecke) ist damit nicht eingehalten; die Aufrufe liegen unter 120. Auf dem Handy entfällt das Schattenbild, dort sind es weniger – nicht gemessen.
- Web-Paket: `index.pck` 56 MB (vor der Grafikprobe 44 MB; die PC-Modelle der Probe sind vom Web-Export ausgenommen, `export_presets.cfg`).
- Licht: Der Kompatibilitäts-Renderer zeigt dieselben Lichtwerte deutlich heller. `LevelLook` setzt dort Sonne 0,68 und Umgebungslicht 0,40 (PC: 1,35 und 0,85), schaltet Glühen ab und nimmt nur ein Schattenbild; Schatten werfen dort nur Gelände, Requisiten, Palmen und die Turmräder.
- Web-Build 20261225063444 lokal im Browser geladen: `/grafik/` und Welt 1 ohne Konsolenfehler.

**Als Nächstes**
1. Seine Rückmeldung zur Grafikprobe abwarten: Trifft sie Vorlage A? Was soll anders?
2. Nachbessern, was er nennt, und die offenen Punkte unten.
3. Erst nach seiner Freigabe Welt 1 umstellen, über die Generatoren. An `klapperklippen.tscn` und `kurbelhain.tscn` wird vorher nichts geändert.

**Offen an der Grafikprobe**
- Baumhaus und schwebende Inseln sind Kulisse: Man kommt nicht hinauf (Strickleiter ohne Kletterfunktion, kein Seilweg). Mühle und Leuchtturm haben keine Innenräume.
- Die neuen Orte sind schlichter gebaut als das Gelände: glatte Flächen mit gemalter Farbe, die Baumkrone aus runden Ballen, die Fels-Unterseiten der schwebenden Inseln ohne Skulptur.
- Fels: Steine wirken weiter wie gemauert; der Turm ist nach dem Umbau heller, aber gleichmäßig.
- Meer: Die Grenze des feinen Wassernetzes ist von oben noch schwach zu sehen.
- Browser-Fassung: Dreiecke über dem Budget (siehe oben). Nötig wären Gelände in Stücken, die außer Sicht entfallen, noch sparsamerer Bewuchs und eine sparsamere Figur.
- Nicht geprüft: Bildrate auf PC und Handy; Wind, Wasser, Mühlenflügel und Zahnräder in Bewegung (nur Standbilder angesehen); Ton; Kamera am Wendelpfad und unter dem Baum; die Fassung auf einem echten Handy.
- Ob sich beim Umstellen von Welt 1 die Form des Geländes ändern darf (rundere Klippen bei gleichen Wegen) oder nur Oberflächen, Bewuchs und Licht.
