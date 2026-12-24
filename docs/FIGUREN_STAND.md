# Figuren und Grafikstil – aktueller Stand (24.12.2026)

**Entschieden**
- Heldenduo: Otter **Marlo** und Papageiendame **Odette** (rotzfrech, aber elegant, extrem klug, eloquent, wickelt alle um den Finger).
- Grafikstil: Blatt „The Moor Explorers“ (Variante D), Datei `docs/konzept/stil_otter_moor_entdecker.png`, Canva-Bild `MAHel_Wgp_A`.
- Titelbild mit beiden: Canva-Bild `MAHemRbK5iI`. Konzeptblatt Odette: Canva-Bild `MAHemYHh2tA`.
- PC steht im Vordergrund, Browser und Handy sind die vereinfachte Fassung.

**Marlo in 3D: Aussehen fertig, wartet auf Rückmeldung (kein Skelett, noch nicht im Spiel)**
- Ansehen: https://ercan1987.github.io/cogwild/marlo/ (vereinfachte Browser-Fassung), auf dem PC Startargument `-- --marlo` oder Szene `scenes/characters/marlo_buehne.tscn`.
- Bilder der PC-Grafik: `docs/konzept/marlo_3d/`.
- Figur für andere Szenen: `scenes/characters/marlo_model.tscn` (Modell, Fell, Materialien).
- Bauen: `python3 tools/blender/marlo/build_marlo.py` (ca. 2 min). Der Körper wird als eine Skulptur modelliert, dann in saubere Vierecke umgerechnet.
  `body.py` Körper, `cloth.py` Hut, `pack.py` Rucksack, `details.py` Gurte/Seil/Zähne/Lider/Augen, `paint.py` Fellfarben. Bühne: `build_stage.py`.
- Fell: `assets/shaders/fur.gdshader` + `src/visual/fur_shells.gd` (28 Schichten am PC, 12 in Browser/Handy).
- Prüfbilder: `tools/tests/marlo_shot.tscn` (Vulkan = PC, opengl3 = Browser).

**Als Nächstes (erst nach Freigabe des Aussehens)**
- Dreiecke: zurzeit rund 126.000 ohne Fellschichten, davon 76.500 für Hut, Rucksack, Gurte. Für PC in Ordnung, für Browser/Handy über dem Budget: leichtere Fassung nötig.
- Skelett und Animationen für Marlo, danach Odette in 3D, dann Rusty & Pip im Spiel ersetzen.

**Offen**
- Abstand zu Banjo-Kazooie: Vorschlag, dass Odette nie im Rucksack sitzt.
- Moves neu zuordnen (bisher auf Rusty & Pip bzw. die Libelle geschrieben), danach Spec und Dialoge anpassen.

**Andere Varianten (Canva):** A `MAHelp2BsaQ`, B `MAHel6JBNAE`, C `MAHel3-QPjQ`.
Konzept-Dokument: https://claude.ai/artifact/QjqJMuboLFfQavd1HKxB4B
