# CLAUDE.md — Cogwild (Godot 4 Solo-Projekt)

## Projekt-Identität
**Cogwild** ist ein kompakter 3D-Collectathon-Platformer im Stil klassischer N64-Rare-Spiele (Banjo-Kazooie-Feeling): handgemachte, dichte Welten, Charakter mit Kulleraugen an wichtigen Objekten, präzise Bewegung als Hauptbelohnung.
Vollständige Design-Referenz: `docs/COGWILD_SPEC_V2.md`.

## Technische Leitplanken (NICHT verhandelbar)
- **Engine:** Godot 4 (exakte Version aus `project.godot` beachten — keine APIs aus fremden Versionen raten).
- **Plattformen (Entscheidung 26.12.2026):** Ziel sind **PC, PS5 und Switch 2**. Der Browser ist nur das Testfenster (schnell und überall ausprobieren), kein Ziel für sich. Renderer: `forward_plus` (PC, später Konsolen), im Browser `gl_compatibility`. Level bleiben für alle Fassungen gleich.
- **Qualitätsstufen:** Was gezeichnet wird, bestimmt nicht mehr der Renderer, sondern die Stufe im Autoload `Graphics` (`src/core/graphics.gd`, Stufen als `GraphicsPreset` in `resources/graphics/`): **Sparsam** (ausgedünnte Modelle – der bisherige Browser-Stand), **Mittel**, **Hoch** (volle Modelle, der bisherige PC-Stand), **Ultra**. Wählbar im Einstellungsmenü (Autoload `SettingsMenu`: Esc, P oder Start; am Handy Knopf oben), gespeichert in `user://settings.cfg`; zum Testen `?grafik=0…3` im Browser oder das Argument `grafik=0…3`. Neue Entscheidungen „volles oder sparsames Modell“ immer über `Graphics.simple()` treffen, nie über den Renderer; nur was am Shader hängt (Fell, SSAO), fragt `Graphics.forward()`.
- **Sprache:** Strikt typisiertes GDScript (`var x: float = 0.0`, `func foo() -> void:`). Keine GDExtensions, kein C#, keine externen Plugins mit nativem Code.
- **Performance-Budget (Stufe Sparsam – Browser am Handy):** Max. 120.000 Dreiecke für die Umgebung (am 25.12.2026 von 60.000 angehoben), max. 120 Draw Calls pro Frame, 1 DirectionalLight, Vertex-Colors + 128px-Texturen, farbiger Distanznebel.
- **Audio (Web-Export):** Keine riskanten Multi-Track-Sync-Hacks ohne Browser-Test. Zonen-Musik nutzt sauberes Crossfading (`AudioStreamPlayer` A/B-Deck) oder im Browser verifiziertes `AudioStreamSynchronized`.

## Goldene Regeln für Claude (Anti-Chaos-Protokoll)
1. **Level-Szenen schützen:** Schreibe oder editiere NIEMALS große handgebaute Level-`.tscn`-Dateien (`kurbelhain.tscn`, `klapperklippen.tscn`) direkt, außer ich fordere es explizit an. Erzeugte Szenen (`berg.tscn`, `klapperklippen_neu.tscn`) ändert man in ihrem Generator unter `tools/levelgen/`, nie von Hand. Du baust `.gd`-Skripte, `.gdshader`, `.tres`-Ressourcen und kleine, isolierte Prefab-Szenen (Baukasten-Module).
2. **Kleine, fokussierte Skripte:** Jede Datei hat genau eine Verantwortung und bleibt möglichst unter **150 Zeilen**. Keine monolithischen `player.gd`-Dateien — der Spieler nutzt eine node-basierte `StateMachine`.
3. **Daten statt Magic Numbers:** Alle Bewegungs-, Kamera- und Kampfwerte liegen in eigenen `Resource`-Klassen (`MovementConfig`, `CameraConfig`), im Inspector über `@export` live justierbar.
4. **Texte extern halten:** Alle Dialoge liegen in `res://data/dialogues.csv` (geladen über String-IDs), niemals hart im Code.
5. **Kommunikation:** Signal-Up, Call-Down. Globale Events (Sammelobjekte, Musik-Zonen, UI, Dialoge) laufen über `res://src/core/event_bus.gd` (Autoload `EventBus`).
6. **Bestehenden Prototyp respektieren:** Vor dem Überschreiben oder Löschen alter Prototyp-Dateien immer kurz melden, was migriert oder archiviert wird.
7. **Phasen-Disziplin:** Arbeite strikt an der aktuellen Phase. Implementiere keine Features aus späteren Phasen vorab.

## Ziel-Ordnerstruktur
res://
├── data/                   # dialogues.csv, world_data.json
├── resources/              # .tres Dateien (movement_config.tres, camera_config.tres)
├── assets/
│   ├── models/             # .glb (Blender-Exporte: chars, terrain, props)
│   ├── textures/           # 128x128 handgemalt / Pinselstruktur
│   ├── shaders/            # vertex_toon.gdshader, water.gdshader, fade_occluder.gdshader
│   └── audio/              # music/, sfx/, voices/
├── scenes/
│   ├── player/             # player.tscn, googly_eyes.tscn, drop_shadow.tscn
│   ├── camera/             # camera_rig.tscn, camera_zone.tscn
│   ├── modular_kit/        # Baukasten-Prefabs (terrain/, buildings/, props/)
│   ├── gameplay/           # collectibles/, puzzles/, enemies/, npcs/
│   ├── ui/                 # hud.tscn, dialogue_box.tscn, debug_overlay.tscn
│   └── levels/             # trainingsplatz.tscn, klapperklippen.tscn, kurbelhain.tscn
└── src/
    ├── core/               # event_bus.gd, game_state.gd, save_manager.gd
    ├── player/             # player.gd, movement_config.gd, state_machine.gd + states/
    ├── camera/             # camera_rig.gd, camera_config.gd, camera_zone.gd
    ├── puzzles/            # triggerable.gd, logic_counter.gd, screw_path.gd (@tool)
    └── gameplay/           # collectible.gd, enemy_base.gd, npc_base.gd

## Exakte Bewegungs- & Physik-Kennwerte (Phase 1 Pflicht)
Alle Werte als `@export` in `MovementConfig` (`Resource`):
- **Laufen (analog):** Schleichen `2.5 m/s` bis Rennen `7.5 m/s`; Beschleunigung `0 -> max` in `0.18 s`, Abbremsen in `0.12 s`.
- **Wende-Rutscher:** Richtungswechsel > `150°` bei > `5.5 m/s` löst kurzen Skid (`0.18 s`) + Staub-Partikel aus, danach sofortiger Antritt.
- **Steile Hänge:** Ab `45°` Hangneigung rutscht Rusty kontrolliert ab (`floor_max_angle = deg_to_rad(45.0)`).
- **Sprung-Physik (exakt abgeleitet aus 2.2 m Höhe & 0.36 s Gipfelzeit):**
  - `jump_height = 2.2 m`, `time_to_apex = 0.36 s`
  - `gravity_up = (2 * 2.2) / (0.36^2) ≈ 33.95 m/s²`
  - `jump_velocity = (2 * 2.2) / 0.36 ≈ 12.22 m/s`
  - `gravity_down = gravity_up * 1.6 ≈ 54.32 m/s²`
  - **Variable Jump Cut:** Beim Loslassen vor Gipfel (`velocity.y > 0`): `velocity.y *= 0.45` (ergibt ca. `1.1 m` Kurzsprung).
  - **Apex Hang:** Nahe Gipfel (`abs(velocity.y) < 1.5`) Schwerkraft leicht reduzieren (`0.75 * gravity_up`) für Rare-Sprunggefühl.
- **Gnaden-Zeiten & Kantenhilfe:**
  - Coyote Time: `0.10 s`
  - Jump Buffer: `0.12 s`
  - Kantenhilfe: Verpasst Rusty eine begehbare Kante um bis zu `0.40 m` vertikal, sanfter Step-Up auf die Kante (kein schwerfälliges Hängenbleiben). Seit 26.12.2026 auch beim Laufen am Boden: Absätze bis `0.40 m` steigt die Figur hinauf.
- **Moveset (Rusty & Pip):**
  - **Flattern (Air + Jump halten):** `1.0 s` Dauer, steigt `0.6 m`, sinkt danach mit `1.5 m/s`, 1x pro Sprung (Reset bei Bodenkontakt).
  - **Salto-Sprung (Ducken + Sprung):** `5.0 m` Höhe (`v_y ≈ 18.43 m/s`), `1.5 m` Vorwärtsimpuls.
  - **Schlagfolge (Angriff am Boden, seit 25.12.2026):** bis zu vier Hiebe, wenn rechtzeitig wieder gedrückt wird – Pranke rechts, Pranke links, Tritt, Riesenfaust; je `0.57 s` (Schlusshieb `0.80 s`), Reichweite `1.6 m` bis `2.3 m`, `0.04 s` Hitstop bei Treffer; der schlagende Arm oder das Bein schwillt an. Werte: `combo_*` in `MovementConfig`. Der erste Hieb ist der frühere Krallenhieb (`0.35 s`), auf seinen Wunsch langsamer.
  - **Rolle (Angriff beim Rennen):** `0.60 s` bei `11.0 m/s`, jederzeit durch Sprung abbrechbar (Schwung mitnehmen).
  - **Picken (Angriff in der Luft):** `0.30 s` Luftstopp, Hitbox nach vorn & unten (verlängert Sprünge leicht).
  - **Bohrer-Stampfer (Ducken in der Luft):** `0.30 s` Drehung in der Luft, dann `30.0 m/s` gerade nach unten, Druckwelle Radius `2.5 m`. Einschlag mit Wucht (seit 25.12.2026, auf seinen Wunsch statt Mini-Screenshake): `0.08 s` Hitstop, kräftiges Kamerawackeln (`0.65`), Druckwellen-Ringe, Staub, Brocken und Risse am Boden (`PoundFx`), `0.42 s` Erholung. Werte: `pound_*` in `MovementConfig`.
  - **Fliegen (Fähigkeit `flight`, seit 26.12.2026):** In der Luft noch einmal Springen drücken und halten: Odette steigt aus dem Rucksack, wird groß, packt Marlos Hände mit den Krallen und trägt ihn (Zustand `Flight`, Animation `Fly`). Halten = steigen (`7 m/s`, im Takt ihrer Flügelschläge), loslassen = sinken (`2,2 m/s`), Stick = lenken (`9 m/s`); keine Höhengrenze. Ducken = loslassen und stampfen, Angriff = loslassen und picken. Ersetzt dann das Flattern; die Kamera steigt mit. Vier Animationen: `FlyStart` (Zupacken), `Fly` (Steigen), `FlyGlide` (Sinken), `FlyLand` (Absetzen). Marlo hängt als Pendel unter ihr (Vorlage nach Tempo, Schräglage in der Kurve); Federn, Windstoß und Staub macht `FlightFx` über `EventBus.flight_flap`. Werte: `flight_*` in `MovementConfig`. Zum Ausprobieren: Seite `/flug/` (Berg mit geschenktem Flug). Wann man die Fähigkeit im Spiel bekommt, ist noch nicht entschieden.
  - **Unterwasser-Torpedo (Angriff/Ducken im Wasser):** Kurzer Vorwärtsstoß zum Öffnen von Unterwasser-Truhen & Besiegen von Wassergegnern.
- **Drop Shadow:** Immer ein dunkler, klar sichtbarer Blob-Schatten per vertikalem RayCast direkt unter Rusty auf dem Boden (unabhängig vom Sonnenwinkel).

## Exakte Kamera-Kennwerte (Phase 1 Pflicht)
Alle Werte als `@export` in `CameraConfig` (`Resource`):
- **Standard-Offset:** `9.0 m` Abstand, `2.2 m` über Rusty, `12°` Neigung nach unten, `1.5 m` Look-Ahead in Laufrichtung.
- **Höhe halten (WICHTIGSTER FIX):** Während Rusty in der Luft ist (`!is_on_floor()`), bleibt `camera_target_y` eingefroren und zieht erst bei Landung weich nach. *Sicherheits-Clamp:* Weicht Rusty um mehr als `+4.0 m` nach oben (Salto) oder `-3.5 m` nach unten (Abgrund) ab, folgt die Kamera sanft mit.
- **Steuerung:** Gamepad-Rechter-Stick & Maus (Pointer Lock) drehen frei; `Q`/`E` (bzw. Schultertasten) drehen in `45°`-Sprüngen; sanftes Auto-Follow beim Laufen mit max. `60°/s`.
- **Hindernisse:** `SpringArm3D` verhindert Wand-Clipping; Objekte zwischen Kamera und Rusty werden per Shader/Alpha halbdurchsichtig.
- **Kamerazonen:** `CameraZone` (`Area3D`) übersteuert Winkel/Abstand weich in engen Bereichen & Boss-Arenen.
- **Ego-Blick:** Taste schaltet in Ich-Perspektive zum Umsehen & Zielen (Muttern-Spucker).

## No-Code-Rätsel-System (Editor-Workflow)
- Alle auslösbaren Objekte (`Switch`, `Target`, `EnemyGroup`, `DigSpot`) erben von `Triggerable` und senden das Signal `completed(source)`.
- `LogicCounter` (Node) hat `@export var sources: Array[NodePath]`, `@export var required_count: int` und `@export var reward_target: NodePath` (z. B. Zahnrad spawnen, Tor öffnen).
- `ScrewPath` (`@tool` auf `Path3D`): Verteilt im Editor automatisch `N` Schrauben gleichmäßig entlang einer gezeichneten Kurve.
- `Crank` (Kurbel für die Ramm-Faust): Mit `unwind_time` läuft sie sichtbar ab und ruft dann `reset_method`; `show_timer = true` zeigt die Restzeit am Bildschirm
  (`EventBus.minigame_timer`) und tickt in den letzten 10 s.

## Arbeitsweise pro Aufgabe
1. Lies zuerst die betroffenen Dateien, bevor du Code schreibst.
2. Schlage bei größeren Änderungen kurz den Datei-Plan (3–5 Stichpunkte) vor.
3. Implementiere sauber, vollständig und ohne Platzhalter-TODOs in Kernmechaniken.
4. Nenne am Ende jeder Änderung 2–3 konkrete Test-Checks, die ich im Godot-Editor / Browser direkt prüfen kann.

## Welt 1 wird der Berg (Klapperklippen 3.0, seit 26.12.2026)
Entwurf `docs/KLAPPERKLIPPEN_3.md`, Stand und Tests `docs/BERG_STAND.md`. Szene `scenes/levels/berg.tscn` (erzeugt), online unter `/berg/`.
Zu Beginn jeder Arbeit am Berg zuerst `docs/BERG_STAND.md` lesen. Nach Änderungen an Form oder Weg: `berg_pruef.py`, dann die drei
Tests `berg_lauf`, `berg_aufzug`, `berg_boden`. Jede Zone hat ein Modul `tools/levelgen/berg/zone_*.py` und einen Stationstest
(`tools/tests/berg_hafen_check`); Orte, die Modelle und Level teilen, stehen in `tools/blender/berg/berg_orte.py`.
Neue Sammelsache seit 26.12.2026: Schraubwichtel (`wichtel`); `CollectGoal` macht „alle gesammelt“ zu einer Quelle für den `LogicCounter`.
Höhlen im Berg (seit 26.12.2026, zuerst die Gezeitengrotte): Hohlräume stehen als Abstandsfeld in `tools/blender/berg/berg_grotte.py` und werden aus dem Fels
geschnitten; ihre Wände sind ein eigenes Netz (`FelsGrotte_innen_…`). `InteriorCull` (`src/world/interior_cull.gd`) blendet von drinnen die Außenwelt aus und von
draußen den Inhalt – das Spiel rechnet keine Verdeckung, ohne das sprengt jede Höhle das Budget. Drei Listen: `outside` (aus, wenn die Kamera drinnen ist),
`inside` (Wände, Einbauten, Licht: an bis 13 m vor dem Zugang), `deep` (alles zum Spielen: nur an, wenn die Kamera drinnen ist). Was man vom Zugang aus sehen soll
(Schrauben im Gang), gehört deshalb nicht in die Gruppe der Höhle. Wo von weitem die Wände fehlen, schließt eine dunkle Fläche den Gang
(`scenes/gameplay/world/cave_curtain.tscn`, löst sich beim Näherkommen auf). Licht nur am PC: `PcLight`. `build_berg.py` immer ganz laufen
lassen (mit Gürtel-Nummern nur zum Ansehen). Budget messen: `tools/tests/grafik_views` (wartet je Standort 0,6 s, bis die Nah/Fern-Umschalter fertig sind –
ohne das Warten misst man zu günstig). Tests der Zone 1: `berg_hafen_check`, `berg_grotte_check`; Flug: `flug_check`.
Seit 26.12.2026 (Fehlersuche mit dem Flug): **Alles Massive ist fest.** Bauteile der Bauten werden von selbst zur Stoßfläche (`Build.auto`, `dinge.massiv`:
kein Seil, kein Stoff); was nicht fest sein darf, baut man mit `b.auto = False` (Schienen der Aufzüge). `tools/tests/berg_fest_check` vergleicht
Sichtbares mit Stoßflächen (braucht einen echten Renderer). Jede Scharte hat auf einer Seite eine Rampe hinaus (`Stufe.rampe`, Test `berg_scharten`).
Flug: `LevelInfo.flight_radius` und `flight_ceiling` begrenzen die Welt. Erste Füllung aller Schultern: `tools/levelgen/berg/zone_schultern.py`
(Schraubenspuren, Wichtel je Schulter → Zahnrad über `CollectGoal.members`, Käfernester, Kisten, Sprungpilze in den Scharten; `FarHide` blendet
Stationen in der Ferne aus). `berg_fuell_check` prüft jeden Ort; was verbaut ist oder schwebt, kommt in `fuell_aus.json` und entfällt.
Die Helden heißen Marlo und Odette – neue Texte nie mit Rusty oder Pip schreiben.

## Web-Build
`build_web.sh` exportiert einmal nach `docs/`. Die Unterseiten (`/berg/`, `/welt1/`, …) enthalten nur eine kleine `index.html` mit
`<base href="../">`; das Level wählt `src/core/boot.gd` nach der Adresse. `/flug/` ist der Berg mit geschenkter Flug-Fähigkeit (`GameState.gifts`, kommt nicht in den Speicherstand). Neue Unterseite: in `SEITEN` in `build_web.sh` und in `boot.gd` eintragen.
