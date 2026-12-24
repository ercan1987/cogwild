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

**Odette in 3D: dritte Fassung, Gesicht neu nach ausgemessener Vorlage, wartet auf Rückmeldung (kein Skelett, noch nicht im Spiel)**
- Rückmeldung zur ersten Fassung (24.12.2026): sah nicht aus wie das 2D-Konzept. Deshalb wird jetzt immer Bild neben Bild geprüft: `docs/konzept/odette_3d/vergleich_konzept.jpg`.
- Rückmeldung zur zweiten Fassung (24.12.2026): das Gesicht sah nicht aus wie die Vorlage. Kopf, Augen, Schnabel, Mund und Brauen sind jetzt nach Messpunkten aus `docs/konzept/odette/gesicht_vorn_gross.png` gebaut; Vergleich: `docs/konzept/odette_3d/vergleich_gesicht.jpg`. Messwerte stehen als Tabellen oben in `odette_body.py` (`AIM`, `EYE`, `LID`, `WIDE`, `RIDGE`, `SIDE`, `WIDTH`, `edge`) und in `odette_paint.py` (`cream`, Brauen).
- Ansehen: https://ercan1987.github.io/cogwild/odette/ (Knopf wechselt die Haltung), beide zusammen: https://ercan1987.github.io/cogwild/helden/. Am PC `-- --odette` bzw. `-- --helden`.
- Bauen: `python3 tools/blender/odette/build_odette.py` (ca. 1,5 min; `--neutral` ohne Kopfneigung fürs Skelett). `odette_body.py` Kopf/Schnabel/Rumpf aus einem Guss, `odette_paint.py` Gesicht (Lidschatten, Brauen, Lächeln), `odette_feathers.py` Haube, Ärmel, Umhang, Flügel, Schleppe, `odette_dress.py` Schaltuch, Broschen, Augenglas, Wimpern.
- Merkmale, die stimmen müssen: glattes Gesicht, Schnabel wächst aus der Stirn und hakt über den Mund, schiefes geschlossenes Lächeln, Mandelaugen mit Lidschatten, pflaumenfarbene Kappe mit Spitze, Haube fällt nach hinten rechts, Farben gedeckt.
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
