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

**Als Nächstes**
1. Seine Wahl abwarten (A, B, C oder eine Mischung).
2. Grafikprobe in 3D: ein Stück Level von rund 40 × 40 m im gewählten Look, an der Vorlage gemessen (Farben, Formen, Dichte des Bewuchses): runde Geländekanten mit Grasüberhang, gemalte Texturen, Gras, Schilf, Bäume, Wasser mit Schaumrand, Himmel, Licht, Dunst. PC zuerst, Browser vereinfacht. Er gibt frei.
3. Erst danach die Welten umstellen, über die Generatoren. An den Level-Dateien (`klapperklippen.tscn`, `kurbelhain.tscn`) wird vorher nichts geändert.

**Offen**
- Wie weit die 3D-Fassung an ein gemaltes Konzeptbild herankommt, zeigt erst die Grafikprobe. Stil, Farben, Formen und Licht sind das Ziel; so viel Kleinkram an jeder Stelle wie im Bild schafft die Browser-Fassung nicht.
- Ob sich die Form des Geländes ändern darf (rundere Klippen bei gleichen Wegen) oder nur Oberflächen, Bewuchs und Licht: mit der Grafikprobe klären.
