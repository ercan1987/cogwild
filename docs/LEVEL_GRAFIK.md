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

**Grafikprobe (25.12.2026, wartet auf seine Freigabe)**
- Szene `scenes/levels/grafikprobe.tscn`: Ankunftsstrand mit Boot und Laterne, Landbrücke mit Steinplattenweg, zwei Grasterrassen, Rampe, Teich mit Wasserfall, Hügel, Felsnadel, Fuß des Klapperfelsens mit Messingrädern und Ausguck, ferne Inseln; rund 52 × 44 m Land. Marlo und Odette laufen und schwimmen darin (Lauffläche, Meer als Schwimmbereich, Meeresboden und Rand bei 70 m).
- Aufruf: im Browser `/grafik/` (https://ercan1987.github.io/cogwild/grafik/), am PC mit dem Startargument `--grafik`. Die Seite heißt nicht „grafikprobe“, weil `boot.gd` bei „probe“ in der Adresse die Moorprobe startet.
- Bilder: `docs/konzept/level/grafikprobe_vergleich.jpg` (Vorlage A über der PC-Fassung, gleicher Blick), `grafikprobe_pc.jpg`, `grafikprobe_browser.jpg`.
- An den Level-Dateien (`klapperklippen.tscn`, `kurbelhain.tscn`) wurde nichts geändert.

**So wird sie gebaut (alles aus Skripten, nichts von Hand)**
- `python3 tools/blender/umwelt/build_grafikprobe.py [gelaende] [pflanzen] [dinge]` schreibt nach `assets/models/grafikprobe/`: `gelaende.glb` / `gelaende_leicht.glb`, `pflanzen.glb` / `pflanzen_leicht.glb`, `streuung.glb` / `streuung_leicht.glb`, `dinge.glb`. Dauer: Gelände etwa eine Minute, der Rest wenige Sekunden.
- `probe_plan.py`: Grundriss als Funktionen von (x, y) – Küste, Sand, Graskörper mit Höhen, Weg, Turm, Teich. `gelaende.py`: daraus Fels (3D-Skulptur mit zurückgesetzter Wand) und eine eigene, überhängende Grasdecke, Sand, Wasser, Wegplatten, Brocken und die Lauffläche (`Boden-colonly`). `pflanzen.py`: 15 Pflanzen und Kiesel. `streuung.py`: wo was wächst (Gras dichter am Weg und an Kanten, Blumen in Gruppen, Ranken an den Kanten). `dinge.py`: Boot, Laterne, Pfosten mit Seil, Zahnräder, Hütte, Wasserfall, Teich, Inseln. `texturen.py` und `himmel.py`: gemalte Kacheltexturen und das Wolkenband nach `assets/textures/umwelt/`.
- Masken stehen als Punktfarbe in den Netzen (Fels: Helligkeit, Moos, Nässe; Wasser: Tiefe und Ufernähe; Pflanzen: gemalte Farbe + Windstärke; Requisiten: Farbe + Metall). Dadurch läuft alles in beiden Renderern gleich, ohne Tiefenbild.
- Shader in `assets/shaders/`: `cliff_rock`, `grass_cap`, `beach_sand`, `shore_water`, `painted_sky`, `foliage`, `painted_prop`, `fall_band`. Der vorhandene `waterfall.gdshader` der Level bleibt, wie er ist.
- Skripte: `src/visual/renderer_model.gd` (volles oder sparsames Modell je Renderer), `src/visual/scatter.gd` (Bewuchs als MultiMesh aus den Streu-Punkten), `src/visual/spin_group.gd` (drehende Zahnräder), `src/world/level_look.gd` (Licht der vereinfachten Fassung). `src/core/device_profile.gd` lässt Umgebungen mit dem Merkmal `fertiger_look` unangetastet.
- Prüfen: `tools/tests/grafik_views.tscn` (feste Ansichten als Bilder, zählt Dreiecke und Zeichenaufrufe; „vorlage“ = Blick des Konzeptbilds), `tools/tests/grafik_walk.tscn` (setzt die Figur an Stellen ab und meldet Höhe und Zustand).

**Gemessen (25.12.2026)**
- PC (Forward+): 0,8 bis 2,1 Mio. Dreiecke im Bild ohne Figur (Gelände rund 550.000, Bewuchs rund 520.000, dazu Schattenbilder), 78 bis 104 Zeichenaufrufe; mit Figur 6,8 Mio. (das Fell). Bildrate nicht gemessen: hier gibt es keine Grafikkarte.
- Browser/Handy (Kompatibilität): 113.000 bis 149.000 Dreiecke im Bild ohne Figur, 66 bis 70 Zeichenaufrufe; mit Figur 283.000 und 103 Aufrufe. Das Budget aus `CLAUDE.md` (60.000 Dreiecke) ist damit nicht eingehalten; die Aufrufe liegen unter 120.
- Web-Paket: `index.pck` 55 MB statt 44 MB (die PC-Modelle der Probe sind vom Web-Export ausgenommen, `export_presets.cfg`).
- Licht: Der Kompatibilitäts-Renderer zeigt dieselben Lichtwerte deutlich heller. `LevelLook` setzt dort Sonne 0,68 und Umgebungslicht 0,40 (PC: 1,35 und 0,85) und schaltet Glühen ab; damit liegen Sand, Fels und Gras in beiden Fassungen nah beieinander.

**Als Nächstes**
1. Seine Rückmeldung zur Grafikprobe abwarten: Trifft sie Vorlage A? Was soll anders?
2. Nachbessern, was er nennt, und die offenen Punkte unten.
3. Erst nach seiner Freigabe Welt 1 umstellen, über die Generatoren. An `klapperklippen.tscn` und `kurbelhain.tscn` wird vorher nichts geändert.

**Offen an der Grafikprobe**
- Weniger reich als die Vorlage: Es fehlen Windmühle, Riesenbaum, Hafen mit Kran, Leuchtturm, schwebende Inseln mit Seil und der Wendelpfad am Felsturm.
- Fels: Der Turm ist dunkler und gleichmäßiger als im Bild; die Steine wirken wie gemauert. Wegplatten heben sich zu wenig vom Erdboden ab.
- Palmen wirken von nahem wie Farne (schmale Fiederblätter); Großblattpflanzen und Kiesel sind einfarbig und kantig.
- Meer: In der Ansicht von oben ist die Grenze des feinen Wassernetzes als gerade Kante zu sehen (rund 34 m vor der Küste).
- Browser-Fassung: Dreiecke über dem Budget (siehe oben). Nötig wären Gelände in Stücken, die außer Sicht entfallen, und noch sparsamerer Bewuchs.
- Nicht geprüft: Bildrate auf PC und Handy, Wind und Wasserbewegung im laufenden Bild (nur Standbilder angesehen), Ton, Kamera an den Klippen, ob man überall hinkommt (Lauffläche an 16 Stellen geprüft).
- Ob sich beim Umstellen von Welt 1 die Form des Geländes ändern darf (rundere Klippen bei gleichen Wegen) oder nur Oberflächen, Bewuchs und Licht.
