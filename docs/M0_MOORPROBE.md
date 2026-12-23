# Meilenstein M0 – Moorprobe (Technik- und Rätsel-Probe)

Spielbar unter `/probe/` (z. B. https://ercan1987.github.io/cogwild/probe/), lokal mit `godot --path . -- --probe`.
Zweck: Bevor die große Welt gebaut wird, beweist M0 alle neuen Grundlagen an einem kleinen, vollständigen Abschnitt.

## Was M0 beweist

| Baustein | Umsetzung |
|---|---|
| Weltuhr | Autoload `WorldClock` (Morgen/Mittag/Abend/Nacht), Werte in `resources/time_of_day.tres`, Zeiger-Kurbeln (`ClockCrank`), `TimeEnvironment` (Licht/Himmel/Nebel), `TideFollower` (Ebbe/Flut), `TimeVisibility` (z. B. Leuchtpilze nur nachts), Uhrzeit oben im HUD |
| Rätsel-Baukasten 2.0 | `Interactable` (F-Taste, nur das nächste Objekt reagiert), `WaterBasin` + `BasinPump` (Becken-Logik), `ConditionLever` (Bedingungen: Becken leer, Tageszeit), `CodeDial` + `DialLock` (Zahlenschloss), `MudLid` (Stampfer), `Carryable` + `ItemSocket` (Tragen/Einsetzen), `Mechanism` + `CuckooDoor` (Uhrwerk), `ReadableSign`, `ReachMarker` |
| Pip allein | `PipSolo`, `PipTube` sind gebaut und getestet, werden aber erst ab Welt 3 (Mira) eingesetzt; in der Moorprobe nicht mehr verbaut |
| Hilfe | `PuzzleChain` + Taste **H**: Pip gibt Tipps in 3 Stufen (Richtung → Werkzeug → Lösung), gefundene Tipps im Rätselbuch (`GameState.journal`) |
| Volumen-Felsen | `tools/blender/volume_rock.py`: Gelände als Distanzfeld → Marching Cubes → ausgedünnt, Vertex-Farben je Fläche. Echte Überhänge, Felsbogen, Felsnadel mit Pilzkappe, Gänge im Fels, hohler Baumstumpf, hohler Berg |
| Nachladen | `RegionStreamer`: der Hohle Berg lädt im Tunnel nach und wird wieder entladen; Fernsicht-Modell (700 Dreiecke) steht solange an seiner Stelle; Eingesammeltes bleibt weg (`GameState.taken`) |

## Die Rätselkette (4 Zahnräder, 14 Schritte)

1. **Versunkene Schleusen:** Drei Becken A→B→C, Pumpe C drückt nur bei Ebbe (Morgen) ins Moor, jede Pumpe nur in ein leeres Becken.
   Lösung C, B, C, A, B, C. Dann bei **Flut** (Abend) die Schleuse ziehen → Tor zur Werkstatt, Zahnrad 1.
2. **Werkstatt:** Notiz des Uhrmachers (drei Uhren: Rot im Schlamm, Grün auf dem Dach, Blau mit Glühholz-Zeigern).
   Rot freistampfen (nicht bei Flut), Grün nur von oben sichtbar (Simse → Felsbogen → Felsnadel), Blau nur nachts → Tresor 4-9-2, Zahnrad 2 und Hemmung.
   Abkürzung: Riegel innen öffnet den Gang zurück ins Dorf.
3. **Kuckucksstumpf:** Gitter ist von innen verriegelt; die Zugschnur des Riegels führt zur Zielscheibe über dem Gitter → mit dem Muttern-Spucker treffen. Die Messingröhre trägt nur ein Schild (Vorgeschmack auf Pip-Solo in Welt 3). Hemmung tragen und einsetzen → Uhrwerk läuft.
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

## Feinschliff nach der Design-Analyse (Dez. 2026)

**Belohnung und Rückmeldung**
- Audio-Autoload `Audio`: Musik mit A/B-Überblendung je Welt (`LevelInfo.music`), Jingles mit Ducking, Geräusche für Moves, Landungen, Sammeln, Rätselteile, Stimmen-Gebrabbel je Sprecher (`resources/audio_config.tres`).
- Kamerafahrt (`CameraShowcase`): Tor, Uhrwerk und versteckte Zahnräder zeigen kurz, was sich verändert hat. Springen überspringt.
- Zahnrad-Sprüche von Pip/Rusty nach dem Jubel (`quip_*` in `dialogues.csv`).

**Speicherstand** (`SaveManager`, `user://cogwild_save.json`)
- Speichert automatisch nach Fortschritt, Tageszeitwechsel und alle 15 s: erledigte Rätselteile, Becken, Drehräder, getragene Objekte, Zähler, geholte Sammelobjekte, Tagebuch, Position (nur auf festem Boden).
- Beim Laden wird alles still eingespielt (keine Jingles, Kamerafahrten oder Meldungen außer „Spielstand geladen“).
- Neu anfangen: `?neu` an die Adresse hängen.

**Bedienung**
- Zeiger-Kurbel: F = vor, Hieb = zurück; der Hinweis zeigt vorher, welche Tageszeit kommt.
- Drehrad: F = +1, Hieb = −1, F halten dreht schnell weiter.
- Flutmarken (Pegel mit Ebbe/Mittag/Flut) am Dorf, an den Becken und am Stumpf, Hochwasser-Strich im Stumpf.
- Orangefarbenes „!“ über dem Schleusenschild markiert den Start der Rätselkette, bis der erste Schritt erledigt ist.

**Leveldesign**
- Nordsteg statt 80 m geradeaus: Lücke zum Springen, Fischer-Insel mit Fischer Quak (nur morgens), Zickzack, Möwen-Drohne, zwei Bröckelplanken.
- Ausstiegs-Ranken an den Stegen: Wer ins Moor fällt, springt aus dem Wasser und klettert zurück.
- Tunnel: Leuchtpilze, zwei Rostkäfer, Geheimnische mit Schrauben hinter sprengbarem Fels.
- Seilrutschen zurück: Felsnadel → Dorf, Kuckucksbalkon → Dorf, Berggipfel → Nordklippe.
- Verdiente Abkürzungen im Stumpf: nach Etage 2 bleiben Ranken vom Boden bis Etage 2, nach Etage 3 eine dauerhafte Pilzbrücke.
- Nachts verlöschen die Leuchtpilze unter Rusty – zügig weiterhüpfen.
- Gegner: Rostkäfer auf dem Tragweg (mit der Hemmung kann Rusty nicht hauen), Möwen-Drohne am Felsbogen.
- Bewohner mit Tagesablauf: Laternenmacherin Motte und Frösche nachts, Falter tagsüber.

**Tests**: `m0_check` (Kette), `m0_extra_check` (Feinschliff, 19 Prüfungen), `save_check` (Speichern/Laden, 10 Prüfungen).

## Spielfluss: Abholen → Einleiten → Durchführen → Weiterschicken (Dez. 2026)

**Abholen**
- Beim ersten Start (kein Speicherstand) fliegt die Kamera über das Moor zur stehenden Kuckucksuhr und zurück zu Rusty (`CameraFlight`, Springen überspringt). Pip und Rusty sagen in drei Zeilen, worum es geht.
- Rusty startet mit Blick zum Dorfplatz; das Steuerungsschild ist weg. Hilfe kommt als kurzer Zuruf unten links genau dort, wo man sie braucht (`ContextTip` → `PipCallout`): Kurbel, Ranken, Flattern, Zielen, Truhe.

**Einleiten (eine Mechanik nach der anderen)**
1. Dorf-Kurbel auf Morgen: Das Moor fällt sichtbar, in der Ebbe-Bucht östlich vom Dorfplatz taucht ein Schlammpfad mit Schraubenspur auf (Schritt „Erste Ebbe“).
2. Am Ende des Pfads Ranken am Ausguck, dann drei Plattformen mit Sprung + Flattern → Einstiegs-Zahnrad nach etwa 2 Minuten.
3. Oben: freie Übungs-Zielscheibe auf einem Pfahl (Treffer → Honig) und ein Seil hinüber zum Steg vor den Becken.
4. Erstes Becken allein (C ins Moor), Belohnung: Truhe am Grund von Becken C (Ramm-Faust). Erst danach die Reihenfolge B → C, A → B.

**Weiterschicken**
- `ChainGuide` (Wegweiser der Rätselkette): Ist ein Schritt gelöst, zeigt die Kamera nach dem Ergebnis kurz das nächste Ziel, Pip ruft dazu einen Satz (`weiter_moor_<n>`). Liegt das Ziel nah, gibt es nur Zuruf und Markierung.
- Über dem aktuellen Ziel schwebt ein pulsierendes „!“, das in der Nähe verschwindet. Such-Schritte (Uhr im Schlamm) bekommen bewusst keine Markierung.
- Nach 90 s ohne Fortschritt ruft Pip leise die erste Tipp-Stufe und erinnert an H (`nudge_after`, 0 = aus).
- Am Ende zeigt die Kamera den Nordtunnel zum Berg – das nächste große Ziel.
- Leitpunkte: große Uhr außen am Stumpf (Zeiger läuft, sobald das Uhrwerk tickt), Laterne auf der Felsnadel, Leuchtpilze im Tunnel.

**Durchführen**
- Kisten mit Honig auf den langen Stegen (zu den Becken, Tragweg zum Stumpf).
- Fangnetz im Stumpf (`FallCatcher`): Wer nach Etage 3 von den drehenden Armen fällt, landet wieder auf Etage 3 statt ganz unten.
- Kamerafahrten, Zurufe und Tipps warten, bis Jubel und Dialoge vorbei sind.

**Tests**: `m0_einstieg_check` (Einstieg mit echter Steuerung, Wegweiser, Schubs, Fangnetz).

## Erkenntnisse für M1

- Volumen-Gelände: 0,6-m-Raster reicht für Simse ab 1,2 m Breite; schmalere Kanten gehen beim Ausdünnen verloren.
- Innenräume brauchen eine eigene helle Palette (nur ein Sonnenlicht, kein Schatten-Licht von unten).
- Plattformen, die sich gegeneinander drehen, sind zu knapp; gleichlaufende Treppen mit Versatz lesen sich besser und sind trotzdem fordernd.
