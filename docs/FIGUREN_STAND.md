# Figuren und Grafikstil – aktueller Stand (24.12.2026)

**Entschieden**
- Heldenduo: Otter **Marlo** und Papageiendame **Odette** (rotzfrech, aber elegant, extrem klug, eloquent, wickelt alle um den Finger).
- Grafikstil: Blatt „The Moor Explorers“ (Variante D), Datei `docs/konzept/stil_otter_moor_entdecker.png`, Canva-Bild `MAHel_Wgp_A`.
- Titelbild mit beiden: Canva-Bild `MAHemRbK5iI`. Konzeptblatt Odette: Canva-Bild `MAHemYHh2tA`.
- PC steht im Vordergrund, Browser und Handy sind die vereinfachte Fassung.

**Marlo in 3D: Aussehen fertig (kein Skelett, noch nicht im Spiel)**
- Ansehen: https://ercan1987.github.io/cogwild/marlo/ (vereinfachte Browser-Fassung), am PC Startargument `-- --marlo`.
- Bauen: `python3 tools/blender/marlo/build_marlo.py` (ca. 2 min). `body.py` Körper, `cloth.py` Hut und Seerosen, `pack.py` Rucksack, `details.py` Gurte/Seil/Zähne/Lider/Augen, `paint.py` Fellfarben, `bakery.py` gemeinsame Bauschritte (backen, exportieren).
- Fell: `assets/shaders/fur.gdshader` + `src/visual/fur_shells.gd`. Figur: `scenes/characters/marlo_model.tscn`. Bilder: `docs/konzept/marlo_3d/`.

**Odette in 3D: vierte Fassung, Augen und Schnabel deckungsgleich zur Vorlage ausgemessen, wartet auf Rückmeldung (kein Skelett, noch nicht im Spiel)**
- Rückmeldungen am 24.12.2026: 1. Fassung sah nicht aus wie das 2D-Konzept, 2. Fassung: Gesicht passt nicht, 3. Fassung: Schnabel passt noch nicht, Augen noch nicht ganz – Ziel ist 1:1 wie die 2D-Vorlage.
- Arbeitsweise seit der 4. Fassung (bitte beibehalten): nicht nach Augenmaß, sondern messen.
  - `python3 tools/blender/odette/vorlage_vorschau.py [ordner] [weit]` zeichnet Kopfform + Bemalung in 13 s ohne Blender/Godot aus der Kamera des Prüfbilds und legt sie über die Vorlage (`vorschau.png`: Vorlage | Vorschau | halb/halb). `pick()` darin rechnet Bildpunkte der Vorlage in Modellkoordinaten um.
  - `python3 tools/blender/odette/vorlage_messen.py` legt die Vorlage von vorn auf die Kopfform (`frontal.png`); `project()` rechnet Modellpunkte ins Vergleichsbild.
  - Echtes Prüfbild: `marlo_shot.tscn -- <ordner> odette konzept`, Vergleich `docs/konzept/odette_3d/vergleich_gesicht.jpg` und `vergleich_raster.jpg` (mit Raster, rechts halb/halb), von vorn und von der Seite `gesicht_vorn_seite.jpg`.
- Was die Messung ergeben hat (steht als Werte oben in `odette_body.py`, `odette_paint.py`, `odette_dress.py`):
  - Kopf 4° geneigt (`POSE`), Gesicht vorn breiter (Schläfen/Wangen), Kiefer läuft zum Kinn schmaler zu.
  - Augen: groß und rund, oben vom schweren Lid gerade abgeschnitten (`LID`, `TOP`/`LOW`), Iris füllt die Öffnung fast aus, Seitenblick zur Kamera (`TOE`, `LOOK`), breiter Lidstrich mit Schwung, malvenfarbenes Lid bis zur Lidfalte.
  - Schnabel: schmaler Haken wie eine Nase mit steilen Wänden (`RIDGE`, `HOOK`, `STEEP`), unten stumpf; gleiche Farbe wie das Gesicht. Die Mundlinie ist nicht der Schnabelrand, sondern die Unterkante der Oberlippe (`edge`, `head`).
  - Schiefes Lächeln: ihr rechter Mundwinkel höher und kräftig gezeichnet, links nur ein Grübchen; Brauen ungleich (`BROWS`).
  - Die Mundlinie wird beim Bemalen auf das tatsächliche Netz gelegt, sonst reißt sie ab oder verschmiert von der Seite.
- Bühnenlicht kommt jetzt wie auf dem Konzeptblatt von rechts oben (`figuren_buehne.tscn`, gilt auch für Marlo).
- Ansehen: https://ercan1987.github.io/cogwild/odette/ (Knopf wechselt die Haltung), beide zusammen: https://ercan1987.github.io/cogwild/helden/. Am PC `-- --odette` bzw. `-- --helden`.
- Bauen: `python3 tools/blender/odette/build_odette.py` (ca. 2,5 min, `--schnell` 1,5 min; `--neutral` ohne Kopfneigung fürs Skelett). `odette_body.py` Kopf/Schnabel/Rumpf aus einem Guss, `odette_paint.py` Gesicht (Lidschatten, Brauen, Lächeln), `odette_feathers.py` Haube, Ärmel, Umhang, Flügel, Schleppe, `odette_dress.py` Schaltuch, Broschen, Augenglas, Wimpern.
- Merkmale, die stimmen müssen: glattes Gesicht, kleiner Hakenschnabel wie eine Nase, schiefes geschlossenes Lächeln, große runde Augen unter schwerem Lid mit Seitenblick, pflaumenfarbene Kappe mit Spitze, Haube fällt nach hinten rechts, Farben gedeckt.
- Drei Haltungen als fertige Netze: `Odette_Steht` (Hüfte), `Odette_Zeigt` (Umhang + erhobener Flügel), `Odette_Fliegt`; Umschalten über `pose` in `src/visual/bird_look.gd`.
- Federn: `assets/shaders/feather.gdshader`. Figur: `scenes/characters/odette_model.tscn`. Vorlagen: `docs/konzept/odette/`, Bilder: `docs/konzept/odette_3d/`.
- Größe: rund 1,8 m bis zum Scheitel, Marlo rund 2,3 m (2,6 m mit Hut).

**Gemeinsam**
- Bühne: `scenes/characters/figuren_buehne.tscn`, davon abgeleitet `marlo_`, `odette_`, `helden_buehne.tscn`. Prüfbilder: `tools/tests/marlo_shot.tscn -- <ordner> <marlo|odette|helden> [zeigt|fliegt] [konzept]` (`konzept` = heller Hintergrund und Blickwinkel des Konzeptblatts) (vulkan = PC, opengl3 = Browser).
- Materialien der Modellteile setzt `src/visual/material_slots.gd`. Nicht als Änderung an den Unterknoten der .glb speichern: das geht beim Export verloren (Textlisten in abgeleiteten Szenen ebenso). Den Web-Build immer im Browser testen.
- Browser-Renderer: `discard` an Federn erzeugt helle Pünktchen, deshalb dort abgeschaltet; dunkle Punktfarben werden im Shader aufgehellt.

**Als Nächstes (erst nach Freigabe des Aussehens)**
- Skelett und Animationen für Marlo, dann für Odette (Flügel mit Schulter/Ellbogen/Handgelenk), dann Rusty & Pip im Spiel ersetzen.
- Leichtere Fassung für Browser/Handy: zurzeit Marlo rund 125.000 und Odette rund 135.000 Dreiecke ohne Fellschichten, Budget dort 60.000 für das ganze Bild.

**Offen**
- Abstand zu Banjo-Kazooie: Vorschlag, dass Odette nie im Rucksack sitzt.
- Moves neu zuordnen (bisher auf Rusty & Pip bzw. die Libelle geschrieben), danach Spec und Dialoge anpassen.

**Andere Varianten (Canva):** A `MAHelp2BsaQ`, B `MAHel6JBNAE`, C `MAHel3-QPjQ`.
Konzept-Dokument: https://claude.ai/artifact/QjqJMuboLFfQavd1HKxB4B
