# Cogwild – Rusty & Pip

Kompakter 3D-Collectathon-Plattformer im Stil der N64-Klassiker (Banjo-Kazooie-Gefühl), gebaut mit Godot 4.8 (GL Compatibility, browserfähig).

- **Spielen – Welt 1 Klapperklippen (Phase 3):** https://ercan1987.github.io/cogwild/
- **Trainingsplatz mit Showroom und Test-Ecken:** https://ercan1987.github.io/cogwild/trainingsplatz/
- **Alter Prototyp:** https://ercan1987.github.io/cogwild/prototyp/
- Regeln für die Entwicklung: [`CLAUDE.md`](CLAUDE.md) · Design-Referenz: [`docs/COGWILD_SPEC_V2.md`](docs/COGWILD_SPEC_V2.md)

## Stand: Phase 3 – Vertical Slice „Klapperklippen“
- **Welt 1** (`scenes/levels/klapperklippen.tscn`, ca. 160 × 160 m): Ankunftsstrand mit Uhrwerk-Boot, Muschelhafen mit
  Leuchtturm und Sandburg-Arena, Windmühlenhügel, Steilklippe, Tiefer See mit Wrack, Brunos Wiese mit schwebender Insel,
  Gezeitenhöhle – 10 Goldene Zahnräder, 100 Schrauben, 5 Aufzieh-Roboter, 2 Öldosen, 5 Uhrwerk-Schlüssel
- **Boss Kapitän Rostzange**: 3 Phasen (Scheren-Hieb, Kanonensalven, Wirbel) – Panzer stampfen, wenn die Scheren im Sand stecken
- **Systeme**: GameState (Zähler, Gesundheit als Honigwaben, Öldosen = +1 Segment), HUD, Dialoge aus `data/dialogues.csv`,
  Zahnrad-Jubel, Schaden/Sturz/Niederlage, Schwimmen & Tauchen mit Luft, Torpedo, Ramm-Faust (Bruno), Muttern-Spucker
- **Gegner & Bausteine**: Rostkäfer, Krabben-Kanone, Möwen-Drohne, Seeigel, Spring-Pad, Windböen, Mühlenflügel, Bonus-Fass,
  Buddel-Stellen, Kurbel, Truhe, Leuchtturm-Stufen, Wolken
- Startszene `scenes/boot.tscn` wählt das Level (Web-Adresse `/trainingsplatz/` bzw. Startargument `--trainingsplatz`)

## Phase 2 – Rusty & Pip, Baukasten, Rätsel-System
- **Rusty & Pip** als Low-Poly-Figur (1.442 Dreiecke, Vertex-Farben, Rigid-Skinning) mit 10 Kernanimationen
  (Idle, Run, Jump, Fall, Flutter, Salto, Claw, Roll, Peck, Pound), `PlayerAnimator` wählt sie passend zum Zustand
- **Kulleraugen** `scenes/player/googly_eyes.tscn`: blinzeln alle 2–5 s, schauen den Spieler an (NPC-Modus)
  oder in Laufrichtung und wackeln nach (Rusty/Pip)
- **Rare-Look-Shader** `assets/shaders/vertex_toon.gdshader` (farbige Schatten, Randlicht, 128-px-Pinselstruktur)
  und Raster-Ausblenden für Objekte zwischen Kamera und Rusty
- **Baukasten**: 26 Bausteine in `scenes/modular_kit/terrain/` und `scenes/modular_kit/props/` (mit Kollision)
- **No-Code-Rätsel**: `Triggerable`, `LogicCounter`, `PoundSwitch`, `HitTarget`, `RewardMover`,
  `ScrewPath` (@tool, verteilt Schrauben entlang einer Kurve) und die Schraube als Sammelobjekt
- **Baukasten-Showroom** nördlich vom Trainingsplatz: alle Bausteine, Mini-Parcours und Rätsel-Demo

## Phase 1 – Bewegung, Kamera & Kurbels Trainingsplatz
- Spieler mit knotenbasierter `StateMachine`: Idle, Move, Air, Flutter, Salto, ClawAttack, Roll, AirPeck, GroundPound
- Alle Kennwerte in `resources/movement_config.tres` und `resources/camera_config.tres` (im Inspector live justierbar)
- Höhenstabile Kamera mit Look-Ahead, 45°-Drehung (Q/E), freier Maus/Stick-Drehung, Kamerazonen, Ego-Blick
- Greybox-Testparcours `scenes/levels/trainingsplatz.tscn` mit Debug-HUD (F3)

## Steuerung
| Aktion | Tastatur | Gamepad |
|---|---|---|
| Laufen | WASD / Pfeile | linker Stick |
| Springen · Flattern (in der Luft nochmal drücken + halten) | Leertaste | A |
| Ducken · + Springen = Salto · in der Luft = Stampfer | Shift / C | Trigger |
| Krallenhieb · beim Rennen Rolle · in der Luft Picken | J / Linksklick | X |
| Kamera 45° drehen | Q / E | Schultertasten |
| Kamera frei drehen | Klick ins Bild, dann Maus | rechter Stick |
| Ego-Blick | V | rechter Stick drücken |
| Reden / Schild lesen | F | Y |
| Alle Zähler zeigen | Tab | Steuerkreuz hoch |
| Ramm-Faust (nach Brunos Befreiung) | Shift + J | Ducken + X |
| Muttern-Spucker | V (Ego-Blick), dann J | rechter Stick drücken, dann X |
| Schwimmen: abtauchen · hoch · Torpedo | Shift · Leertaste halten · J | Trigger · A · X |
| Neustart · Debug-HUD | R · F3 | Back |

## Entwickeln
- Projekt in Godot 4.8 öffnen; Hauptszene ist der Trainingsplatz.
- Messlauf (prüft Sprunghöhen, Flattern, Salto, Kantenhilfe, Rampen, Lücken, Kamera):
  `godot --headless --path . res://tools/tests/phase1_check.tscn`
- Phase-2-Prüfung (Animationen, Baukasten-Kollision, Rätsel-Kette, Schrauben):
  `godot --headless --path . res://tools/tests/phase2_check.tscn`
- Modelle neu bauen (Blender als Python-Modul, `pip install bpy`):
  `python3 tools/blender/build_characters.py` · `build_kit.py` · `build_collectibles.py`
- Phase-3-Prüfungen: `phase3a_check` … `phase3e_check` (3e spielt alle 10 Zahnräder inkl. Boss automatisch durch)
- Weitere Modelle: `build_collectibles.py`, `build_npcs.py`, `build_enemies.py`, `build_gameplay.py`, `build_bosses.py`,
  `build_landmarks.py`, `build_landmarks2.py`, `build_island.py` (Insel-Terrain aus `island_shape.py`)
- Web-Build: `GODOT=/pfad/zu/godot ./build_web.sh` → `docs/` und `docs/trainingsplatz/`
- Der alte Prototyp liegt in `archive/prototype_v1/` (von Godot ignoriert).

## Rechtliches
Eigene Figuren, Musik und Grafik; keine Inhalte von Rare oder Nintendo. Schrift: *Lilita One* (SIL Open Font License, `assets/fonts/OFL.txt`).
