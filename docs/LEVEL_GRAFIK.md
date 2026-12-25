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

**Grafikprobe (25.12.2026, dritte Fassung nach „Bitte alles komplettieren und optimieren“ – wartet auf seine Freigabe)**
- Szene `scenes/levels/grafikprobe.tscn`, rund 52 × 44 m Land. Marlo und Odette laufen und schwimmen darin.
- Orte: Ankunftsstrand mit Boot und Laterne; Landbrücke mit Steinplattenweg; zwei Grasterrassen mit Teich und Wasserfall; Hügel mit Windmühle (Umgang, Schindelhaube, Flügel drehen sich); Felsnadel; Riesenbaum mit Baumhaus und Wendeltreppe; Hafensteg auf Pfählen mit Kran, Kisten, Fässern und festgemachtem Boot; Leuchtturm auf einem Felssockel an der Ostspitze; drei schwebende Inseln mit Hängebrücken und Schatzkiste; Felsturm mit drehenden Messingrädern, Ausguck und Wendelpfad; ferne Inseln.
- Wege (alle mit der echten Steuerung abgelaufen): Hauptweg 99 m vom Strand über Landbrücke, zwei Rampen und den Wendelpfad bis auf die Turmspitze (19 m). Wendeltreppe um den Riesenbaum bis auf die Plattform des Baumhauses. Hängebrücke vom Hügel neben der Mühle auf die oberste schwebende Insel, von dort über zwei weitere Brücken abwärts bis zur Insel mit der Schatzkiste über der Lagune.
- Aufruf: im Browser `/grafik/` (https://ercan1987.github.io/cogwild/grafik/), am PC mit dem Startargument `--grafik`. Die Seite heißt nicht „grafikprobe“, weil `boot.gd` bei „probe“ in der Adresse die Moorprobe startet.
- Bilder in `docs/konzept/level/`: `grafikprobe_vergleich.jpg` (Vorlage A über der PC-Fassung, gleicher Blick), `grafikprobe_pc.jpg`, `grafikprobe_orte.jpg`, `grafikprobe_browser.jpg`.
- An den Level-Dateien (`klapperklippen.tscn`, `kurbelhain.tscn`) wurde nichts geändert.

**So wird sie gebaut (alles aus Skripten, nichts von Hand)**
- `python3 tools/blender/umwelt/build_grafikprobe.py [gelaende] [pflanzen] [dinge]` schreibt nach `assets/models/grafikprobe/` je ein volles Modell für den PC und ein sparsames für Browser und Handy: `gelaende.glb` / `gelaende_leicht.glb`, `pflanzen.glb` / `pflanzen_leicht.glb`, `streuung.glb` / `streuung_leicht.glb`, `dinge.glb` / `dinge_leicht.glb`. Dauer: alles zusammen unter einer Minute.
- `probe_plan.py`: Grundriss als Funktionen von (x, y) – Küste, Sand, Graskörper mit Höhen, beide Rampen, Wendelpfad (`spiral`, `spiral_line`), Weg, Turm, Teich und die Lage aller Orte (`MILL`, `TREE`, `JETTY_A/B`, `LIGHT`, `FLOATERS`). Wer einen Ort verschiebt, ändert ihn nur hier.
- `gelaende.py`: Fels (3D-Skulptur mit zurückgesetzter Wand) und eine eigene, überhängende Grasdecke, Sand, Wasser, Wegplatten, Brocken und die Lauffläche (`Boden-colonly`). `pflanzen.py`: 15 Pflanzen und Kiesel. `streuung.py`: wo was wächst; an den gebauten Orten bleibt es frei (`plan.places`). `dinge.py`: Boot, Laterne, Pfosten mit Seil, Geländer am Wendelpfad, Zahnräder, Hütte, Wasserfall, Teich, ferne Inseln; der Schalter `dinge.LIGHT` baut alles mit weniger Seiten. `orte.py`: Windmühle, Riesenbaum mit Treppe (`stair_points`), Hafen, Leuchtturm, schwebende Inseln mit Brücken (`bridge_lines`), Schatzkiste, zusätzliche Gold-Zahnräder und alle Stoß- und Laufflächen (`Stoss-colonly`: Treppe und Brücken als glatte Rampen). `texturen.py` und `himmel.py`: gemalte Kacheltexturen und das Wolkenband nach `assets/textures/umwelt/`.
- Masken stehen als Punktfarbe in den Netzen (Fels: Helligkeit, Moos, Nässe; Wasser: Tiefe und Ufernähe; Pflanzen: gemalte Farbe + Windstärke; Requisiten: Farbe + Metall). Dadurch läuft alles in beiden Renderern gleich, ohne Tiefenbild.
- Vereinfachte Fassung ohne Schatten der Sonne: `build_grafikprobe.py` malt den Schlagschatten des Geländes in die Punktfarbe des sparsamen Geländes (`shadowed`, Sonnenrichtung `SUN` wie der Knoten „Sonne“ der Szene). Wer die Sonne dreht, baut das Gelände neu.
- Shader in `assets/shaders/`: `cliff_rock`, `grass_cap`, `beach_sand`, `shore_water`, `painted_sky`, `foliage`, `painted_prop`, `fall_band`. Der vorhandene `waterfall.gdshader` der Level bleibt, wie er ist.
- Skripte: `src/visual/renderer_model.gd` (volles oder sparsames Modell je Renderer), `src/visual/scatter.gd` (Bewuchs als MultiMesh aus den Streu-Punkten), `src/visual/spin_group.gd` (drehende Zahnräder und Mühlenflügel), `src/world/level_look.gd` (Licht der vereinfachten Fassung; in der Probe steht `simple_shadows` auf aus). `src/core/device_profile.gd` lässt Umgebungen mit dem Merkmal `fertiger_look` unangetastet.
- Prüfen: `tools/tests/grafik_views.tscn` (feste Ansichten als Bilder, zählt Dreiecke und Zeichenaufrufe; „vorlage“ = Blick des Konzeptbilds), `tools/tests/grafik_lauf.tscn` (steuert die Figur über die Eingabe eine Punktfolge entlang und meldet Hänger; mit `--write-movie` entsteht ein Film des Laufs), `tools/tests/grafik_walk.tscn` (setzt die Figur an Stellen ab und meldet Höhe und Zustand).

**Gemessen (25.12.2026, dritte Fassung)**
- Lauftests ohne Hänger: Hauptweg 99 m in 13,6 s bis auf die Turmspitze; Wendeltreppe bis auf die Plattform des Baumhauses; vom Hügel über alle drei Brücken bis zur Schatzkiste. Steg und Felssockel des Leuchtturms tragen die Figur, Schwimmen im tiefen Wasser geht.
- Browser/Handy (Kompatibilität), Umgebung allein: 42.600 bis 51.100 Dreiecke im Bild, 28 bis 55 Zeichenaufrufe – das Budget aus `CLAUDE.md` (60.000 Dreiecke, 120 Aufrufe) ist für die Umgebung eingehalten (zweite Fassung: 113.000 bis 122.000). Mit Figur 136.000 Dreiecke und 75 Aufrufe: Die Figur allein braucht dort rund 85.000, obwohl ihr Fell schon auf 3 Schichten steht.
- PC (Forward+): 1,3 bis 2,3 Mio. Dreiecke im Bild ohne Figur, 71 bis 165 Zeichenaufrufe; mit Figur 7,1 Mio. (das Fell) und 328 Aufrufe. Bildrate nicht gemessen: hier gibt es keine Grafikkarte.
- Licht der vereinfachten Fassung: Ohne Schatten der Sonne rechnet der Kompatibilitäts-Renderer das Licht in einem Durchgang und zeigt es dunkler als mit Schatten. `LevelLook` hat deshalb zwei Wertepaare: ohne Schatten Sonne 1,25 und Umgebungslicht 0,80 (nah an den PC-Werten 1,35 und 0,85), mit Schatten 0,68 und 0,40. Handys liefen vorher ohne Schatten mit den dunklen Werten – das ist damit behoben, aber nicht auf einem Handy angesehen.
- Bewegung: Zwei Bilder desselben Blicks zu verschiedenen Zeiten unterscheiden sich bei Mühlenflügeln, Gras und Meer; die Bewegung läuft also. Wie sie aussieht, ist nur im Film des Laufs zu sehen.
- Kamera: Film des Laufs über den ganzen Weg im Browser-Renderer angesehen – die Figur bleibt überall im Bild, die Kamera bleibt außerhalb der Turmwand. Am Wendelpfad ragen an zwei Stellen nahe Dinge groß ins Bild (das große Turmrad, die Haube der Mühle).
- Web-Paket: `index.pck` 56 MB (vor der Grafikprobe 44 MB). Web-Build 20261225075418 lokal im Browser geladen: `/grafik/` und Welt 1 ohne Konsolenfehler.

**Als Nächstes**
1. Seine Rückmeldung zur Grafikprobe abwarten: Trifft sie Vorlage A? Gibt er den Look frei?
2. Sparsame Figur für Browser und Handy (siehe „Offen“), damit auch mit Figur das Budget hält.
3. Erst nach seiner Freigabe Welt 1 umstellen, über die Generatoren. An `klapperklippen.tscn` und `kurbelhain.tscn` wird vorher nichts geändert.

**Offen an der Grafikprobe**
- Figur in der Browser-Fassung: rund 85.000 Dreiecke, damit liegt das Bild mit Figur über dem Budget. Nötig ist ein eigenes sparsames Figurenmodell aus der Figuren-Pipeline (`tools/blender/helden/`); einfaches Ausdünnen geht nicht, weil Mund, Schnabel und Lider als Formen im Netz stecken.
- Browser-Fassung ohne Schatten der Sonne: Palmen, Requisiten und Figur werfen dort keinen Schatten (die Figur hat ihren Fleck am Boden), das Gelände trägt gemalte Schatten.
- Gold-Zahnräder und Schatzkiste sind Schmuck, man kann sie nicht einsammeln. Mühle, Leuchtturm und Baumhaus haben keine Innenräume.
- Fels: Steine wirken weiter wie gemauert.
- Nicht geprüft: Bildrate auf PC und Handy; die Fassung auf einem echten Handy; Ton; Kamera auf der Wendeltreppe und auf den Brücken (dort nur der Lauftest, kein Film).
- Ob sich beim Umstellen von Welt 1 die Form des Geländes ändern darf (rundere Klippen bei gleichen Wegen) oder nur Oberflächen, Bewuchs und Licht.
