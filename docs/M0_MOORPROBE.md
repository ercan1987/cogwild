# Meilenstein M0 – Moorprobe (Technik- und Rätsel-Probe)

Spielbar unter `/probe/` (z. B. https://ercan1987.github.io/cogwild/probe/), lokal mit `godot --path . -- --probe`.
Zweck: Bevor die große Welt gebaut wird, beweist M0 alle neuen Grundlagen an einem kleinen, vollständigen Abschnitt.

## Was M0 beweist

| Baustein | Umsetzung |
|---|---|
| Weltuhr | Autoload `WorldClock` (Morgen/Mittag/Abend/Nacht), Werte in `resources/time_of_day.tres`, Zeiger-Kurbeln (`ClockCrank`), `TimeEnvironment` (Licht/Himmel/Nebel), `TideFollower` (Ebbe/Flut), `TimeVisibility` (z. B. Leuchtpilze nur nachts), Uhrzeit oben im HUD |
| Rätsel-Baukasten 2.0 | `Interactable` (F-Taste, nur das nächste Objekt reagiert), `WaterBasin` + `BasinPump` (Becken-Logik), `ConditionLever` (Bedingungen: Becken leer, Tageszeit), `CodeDial` + `DialLock` (Zahlenschloss), `MudLid` (Stampfer), `Carryable` + `ItemSocket` (Tragen/Einsetzen), `Mechanism` + `CuckooDoor` (Uhrwerk), `ReadableSign`, `ReachMarker` |
| Pip allein | `PipSolo` (eigene kleine Steuerung, passt durch 0,7-m-Röhren), `PipTube` (Eingang/Ausgang), Kamera folgt Pip (`camera_focus_changed`) |
| Hilfe | `PuzzleChain` + Taste **H**: Pip gibt Tipps in 3 Stufen (Richtung → Werkzeug → Lösung), gefundene Tipps im Rätselbuch (`GameState.journal`) |
| Volumen-Felsen | `tools/blender/volume_rock.py`: Gelände als Distanzfeld → Marching Cubes → ausgedünnt, Vertex-Farben je Fläche. Echte Überhänge, Felsbogen, Felsnadel mit Pilzkappe, Gänge im Fels, hohler Baumstumpf, hohler Berg |
| Nachladen | `RegionStreamer`: der Hohle Berg lädt im Tunnel nach und wird wieder entladen; Fernsicht-Modell (700 Dreiecke) steht solange an seiner Stelle; Eingesammeltes bleibt weg (`GameState.taken`) |

## Die Rätselkette (3 Zahnräder)

1. **Versunkene Schleusen:** Drei Becken A→B→C, Pumpe C drückt nur bei Ebbe (Morgen) ins Moor, jede Pumpe nur in ein leeres Becken.
   Lösung C, B, C, A, B, C. Dann bei **Flut** (Abend) die Schleuse ziehen → Tor zur Werkstatt, Zahnrad 1.
2. **Werkstatt:** Notiz des Uhrmachers (drei Uhren: Rot im Schlamm, Grün auf dem Dach, Blau mit Glühholz-Zeigern).
   Rot freistampfen (nicht bei Flut), Grün nur von oben sichtbar (Simse → Felsbogen → Felsnadel), Blau nur nachts → Tresor 4-9-2, Zahnrad 2 und Hemmung.
   Abkürzung: Riegel innen öffnet den Gang zurück ins Dorf.
3. **Kuckucksstumpf:** Gitter ist von innen verriegelt → Pip durch die Messingröhre, Riegel ziehen. Hemmung tragen und einsetzen → Uhrwerk läuft.
   Etage 2 nur mit Flut (Wasser steigt im Stumpf), Etage 3 nur nachts (Leuchtpilze), Etage 4 über die drehende Wendeltreppe,
   Kuckuckstür öffnet bei jedem Zeitwechsel → Balkon, Zahnrad 3.

## Bauen und Testen

```
python3 tools/blender/build_moorprobe_terrain.py      # Gelände (Moor, Berg, Fernsicht)
python3 tools/blender/build_moorprobe_props.py        # Bauten und Rätsel-Objekte
python3 tools/levelgen/moorprobe/gen_prefabs.py       # Baukasten-Szenen scenes/moorprobe/
python3 tools/levelgen/moorprobe/gen_moorprobe.py     # scenes/levels/moorprobe.tscn + berg_cell.tscn
godot --headless --path . --import
godot --headless --path . res://tools/tests/m0_check.tscn   # ganze Kette mit echter Eingabe (32 Prüfungen)
```

Alle Maße stehen an einer Stelle: `tools/levelgen/moorprobe/mp_layout.py`.

## Leistung (gemessen)

Höchstwerte an 14 Kamera-Punkten: 41.300 Dreiecke, 82 Draw Calls (Budget 60.000 / 120). Innenräume 10–14 Draw Calls.

## Erkenntnisse für M1

- Volumen-Gelände: 0,6-m-Raster reicht für Simse ab 1,2 m Breite; schmalere Kanten gehen beim Ausdünnen verloren.
- Innenräume brauchen eine eigene helle Palette (nur ein Sonnenlicht, kein Schatten-Licht von unten).
- Plattformen, die sich gegeneinander drehen, sind zu knapp; gleichlaufende Treppen mit Versatz lesen sich besser und sind trotzdem fordernd.
