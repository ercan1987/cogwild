# Klapperklippen 2.0 – Leveldesign (Welt 1)

Gebaut nach den Prinzipien von Banjo-Kazooie, Banjo-Tooie und Donkey Kong 64: ein Wahrzeichen in der Mitte
(Hub-and-Spoke), jede Zone mit eigener Identität, Wege in mehreren Etagen mit Schleifen und Abkürzungen,
Stürze landen meist im Wasser oder eine Etage tiefer, Honig vor schweren Stellen, Schrauben als Brotkrumen.

## Etagen

| Höhe | Was dort liegt |
|---|---|
| 0 m | Strand, Gezeitenhöhle, Hafenbecken, Grotte hinter dem Wasserfall |
| 2 m | Land, Hub-Platz, Brunos Wiese, Seeufer |
| 4–7 m | Kurbelfels, Hüpfsteine, Wiesenstufe, Klippenbank (7), Leuchtturm-Fels (8), Felssockel (9) |
| 10–20 m | Mühlenterrassen (10/15/20), Klippenabsatz (17), Pilz-Simse am Riesenbaum |
| 23–37 m | Klapperfels-Mittelteil (23), Baumhäuser (21–27), Klippenkante (26), schwebende Insel (30), Gipfel (37), Mühlen-Ausguck (34) |
| 38–52 m | Himmelsweide (38), Wetterfels (41,6), Adlerhorst (44), Pilzwolke (46), Uhrwerk-Krone (bis 52) |
| 52–68 m | Kronen-Plateau (52) mit Glockenturm (Glockenstube 59), Windturm-Insel (58), Himmelsgarten (68, höchster Punkt) |
| unter 0 m | Schmugglerhalle unter der Steilklippe (Meeresgrotte), Seegrund und Wrack |

## Zonen und Hauptwege

- **Ankunftsstrand (Süd):** Uhrwerk-Boot, Dünenfels (erster Hüpfer), Brandungsfels (Sprungmuschel → Trittfels → Palme umrunden → Absprung), Felsbogen (gehaltener Muschel-Sprung), Bröckelplatten zur Fasskanzel, Kurbelfels mit Stampf-Schalter (Schlüssel taucht im Meer auf), Bonus-Fass.
- **Klapperfels (Mitte, Wahrzeichen):** Rampe auf den Sockel, Wendelpfad aus 9 Simsen, Geysir → Ranken → Gipfel; Gipfel-Kanone zur schwebenden Insel; Turm-Kanone zur Klippenkante. Im Sockel die **Gezeitenhöhle** (Flut: tauchen, oder Gezeiten-Schalter oben stampfen).
- **Steilklippe (Nord):** Rampe von der Mühlenterrasse auf die Bank, Aufwinde zum Absatz, Felstritte im Wind zur Kante, zwei Höhlen-Durchbrüche zum Meer, drei Zielscheiben (Muttern-Spucker), Seilrutsche von der Kante zum Klapperfels.
- **Tiefer See (West):** Wasserfall-Kaskade (Kante → Absatz → Bank → See) mit Grotte dahinter, Seerosen-Kette, Wrack mit Truhe (Torpedo).
- **Brunos Wiese (Südwest):** Brunos Käfig, Schatzsuche (das X liegt neben dem großen roten Pilz), Wiesenstufe mit Sprungpilz, Riesenbaum mit Pilz-Simsen → Sprungpilz aufs Baumhaus → Wolkenpfad → schwebende Insel → Seilrutsche zurück an den Strand.
- **Muschelhafen (Ost):** Muschels Haus und Käfer-Vorgarten, Hafenbecken mit Stegen, Pfahlhütten (Dächer begehbar), Floß, Hafenkran (Leiter, Ausleger als Sprungbrett ins Becken), Leuchtturm (Kurbel → ausklappende Stufen), Seilrutsche vom Leuchtturm-Fels aufs Hüttendach, Sandburg-Arena.
- **Windmühlenhügel (Nordost):** vier Terrassen (Rampe, Muschel, Bröckeltritte, Ranken), Mühlenstufen bis zum Ausguck, Sandrutsche von der obersten Terrasse mit Absprung ins Meer.

## Himmels-Etagen (Iterationsrunden 1–10)

- **Uhrwerk-Krone:** 9 schwebende Felsen als Wendel vom Gipfel (37) zum Kronen-Plateau (52), dort der Glockenturm mit Leiter (Glockenstube 59, Schlüssel).
- **Adlerhorst:** Felsnadel auf der Klippenkante (26 → 44): Simse im Wind, Ranken bis oben (Schlüssel). Seilrutsche Krone → Adlerhorst, Abkürzung Adlerhorst → See.
- **Himmels-Archipel:** schwebende Insel (30) → Himmelstritte → Himmelsweide (38) → Sprungpilz → Pilzwolke (46) → Aufwind → Windturm-Insel (58) → Felstreppe → Himmelsgarten (68, Insel-Zahnrad) → Seilrutsche zur Krone.
- **Wetterfels:** vom Mühlen-Ausguck über Bröckelplatten (41,6), Wetter-Kanone zur Krone.
- **Hafen-Hochweg:** Kran-Leiter → Hängebrücke → Molenturm → Felstritte → Möwenfels (20, Ölkanne); Seilrutsche vom Leuchtturm-Umgang.
- **Mittlere Etage:** Hochweg vom Brückenfels zum Felssockel, Seequerung über den See zur Klippenbank, Klettersimse an der Steilklippe.
- **Unterwelt:** Loch im Boden von Klippenhöhle 1 → Schmugglerhalle (Roboter, Kisten), Ranken zurück nach oben, Ausgang zum Meer.
- **Baumkronen-Dorf:** drei Riesenbäume mit Pilz-Simsen, Hängebrücken zwischen den Baumhäusern.
- Die großen Höhenzüge hängen zusammen: Krone ↔ Adlerhorst ↔ See, Archipel → Krone, Wetterfels → Krone, Leuchtturm → Möwenfels.

## Zahlen

10 Zahnräder, 100 Schrauben, 5 Aufzieh-Roboter, 5 Uhrwerk-Schlüssel, 2 Ölkannen – dazu Honigtöpfe in Krügen, Kisten und unter Stampf-Stellen.

## Werkzeug

- Geographie: `tools/blender/island_shape.py` (Felsmassive, Durchbrüche, Simse, Rampen), Terrain-Bau: `tools/blender/build_island.py`
- Level-Szene: `tools/levelgen/klapperklippen/gen_kk2.py` (siehe `tools/levelgen/README.md`)
- Tests: `kk2a_check` / `kk2b_check` / `kk2c_check` (alle Wege inkl. Himmels-Etagen mit der echten Steuerung), `kk2_density` (Aktionen in der Nähe), `kk2_budget` (Draw Calls / Dreiecke), `phase3e_check` (alle 10 Zahnräder inkl. Boss)
- Neuer Look (seit 26.12.2026): dieselbe Form und dieselben Aufgaben als `scenes/levels/klapperklippen_neu.tscn`, Gelände aus `tools/blender/welt1/` – siehe `docs/LEVEL_GRAFIK.md` („Welt 1 im neuen Look“).
