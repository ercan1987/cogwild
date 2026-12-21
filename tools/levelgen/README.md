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
