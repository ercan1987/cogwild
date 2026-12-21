# Cogwild – Rusty & Pip

Kompakter 3D-Collectathon-Plattformer im Stil der N64-Klassiker (Banjo-Kazooie-Gefühl), gebaut mit Godot 4.8 (GL Compatibility, browserfähig).

- **Spielen (aktueller Stand, Phase 2):** https://ercan1987.github.io/cogwild/ (auch unter `/trainingsplatz/`)
- **Alter Prototyp:** https://ercan1987.github.io/cogwild/prototyp/
- Regeln für die Entwicklung: [`CLAUDE.md`](CLAUDE.md) · Design-Referenz: [`docs/COGWILD_SPEC_V2.md`](docs/COGWILD_SPEC_V2.md)

## Stand: Phase 2 – Rusty & Pip, Baukasten, Rätsel-System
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
| Neustart · Debug-HUD | R · F3 | Back |

## Entwickeln
- Projekt in Godot 4.8 öffnen; Hauptszene ist der Trainingsplatz.
- Messlauf (prüft Sprunghöhen, Flattern, Salto, Kantenhilfe, Rampen, Lücken, Kamera):
  `godot --headless --path . res://tools/tests/phase1_check.tscn`
- Phase-2-Prüfung (Animationen, Baukasten-Kollision, Rätsel-Kette, Schrauben):
  `godot --headless --path . res://tools/tests/phase2_check.tscn`
- Modelle neu bauen (Blender als Python-Modul, `pip install bpy`):
  `python3 tools/blender/build_characters.py` · `build_kit.py` · `build_collectibles.py`
- Web-Build: `GODOT=/pfad/zu/godot ./build_web.sh` → `docs/` und `docs/trainingsplatz/`
- Der alte Prototyp liegt in `archive/prototype_v1/` (von Godot ignoriert).

## Rechtliches
Eigene Figuren, Musik und Grafik; keine Inhalte von Rare oder Nintendo. Schrift: *Lilita One* (SIL Open Font License, `assets/fonts/OFL.txt`).
