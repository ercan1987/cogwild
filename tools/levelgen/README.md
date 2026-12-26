# Level-Generatoren

`klapperklippen/gen_kk2.py` erzeugt `scenes/levels/klapperklippen.tscn` (Welt 1, Klapperklippen 2.0) aus
`tools/blender/island_shape.py` (Geographie: Grundgelände, Felsmassive, Höhlen, Simse, Rampen) und den
Zonen-Modulen (`kk2_strand`, `kk2_turm`, `kk2_klippe`, `kk2_osten`, `kk2_wiese`).

Reihenfolge nach Änderungen an der Geographie:

```
python3 tools/blender/build_island.py               # Terrain-Modell (.glb) neu bauen
python3 tools/levelgen/klapperklippen/gen_kk2.py    # Level-Szene neu erzeugen
godot --headless --path . --import                  # Godot importiert das neue Terrain
```

Achtung: Der Generator überschreibt `klapperklippen.tscn` komplett. Wer die Szene im Godot-Editor
von Hand weiterbaut, sollte den Generator danach nicht mehr laufen lassen (oder die Änderungen hier nachziehen).

## Welt 1 im neuen Look (seit 26.12.2026)

`klapperklippen/gen_w1.py` erzeugt `scenes/levels/klapperklippen_neu.tscn`: dieselben Zonen-Module, aber Gelände, Licht, Wasser und
Bewuchs im Stil der Grafikprobe (`klapperklippen/w1_look.py`). Die bisherige Szene bleibt daneben bestehen.

```
python3 tools/levelgen/klapperklippen/gen_w1.py     # Szene (zuerst: der Bewuchs hält Abstand zu allem darin)
python3 tools/blender/welt1/build_welt1.py          # Gelände, sparsame Fassung, Lauffläche, Bewuchs (rund 2 Minuten)
godot --headless --path . --import
```

Form und Lauffläche kommen weiter aus `tools/blender/island_shape.py`; die rauen Zusätze (Kuppen, Brocken) trägt
`tools/blender/welt1/w1_form.py` beim Bauen ein. Die Wege-Tests laufen mit
`COGWILD_LEVEL=res://scenes/levels/klapperklippen_neu.tscn` auf der neuen Szene. Stand: `docs/LEVEL_GRAFIK.md`.

## Der Berg – Klapperklippen 3.0 (seit 26.12.2026)

`berg/gen_berg.py` erzeugt `scenes/levels/berg.tscn` und den Weg für die Lauftests (`tools/tests/berg_weg.txt`). Form, Hauptweg und
Aufzüge kommen aus `tools/blender/berg/berg_form.py` und `berg_weg.py`, Licht und Material aus `berg/berg_look.py`.
Stationen je Zone: `berg/zone_hafen.py` (Ankunftsbucht und Muschelhafen), `berg/zone_grotte.py` (Gezeitengrotte und Rostzanges Riff).
Jede Zone schreibt ihre Orte für den Stationstest nach `tools/tests/berg_<zone>_orte.json`.

```
python3 tools/blender/berg/berg_pruef.py     # Entwurf prüfen, ohne zu bauen: Weg frei, Aufzüge frei
python3 tools/blender/berg/build_berg.py     # Gelände, Bauten, Bewuchs (rund 2 Minuten)
python3 tools/levelgen/berg/gen_berg.py
godot --headless --path . --import
```

Die Szene wird vollständig erzeugt – Änderungen gehören in den Generator. Stand, Messwerte und Tests: `docs/BERG_STAND.md`.
