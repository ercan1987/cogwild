# Figuren und Grafikstil – aktueller Stand (24.12.2026)

**Entschieden**
- Heldenduo: Otter **Marlo** und Papageiendame **Odette** (rotzfrech, aber elegant, extrem klug, eloquent, wickelt alle um den Finger).
- Grafikstil: Blatt „The Moor Explorers“ (Variante D), Datei `docs/konzept/stil_otter_moor_entdecker.png`, Canva-Bild `MAHel_Wgp_A`.
- Titelbild mit beiden: Canva-Bild `MAHemRbK5iI`. Konzeptblatt Odette: Canva-Bild `MAHemYHh2tA`.
- PC steht im Vordergrund, Browser und Handy sind die vereinfachte Fassung.

**Marlo in 3D: dritte Fassung (Aussehen nachgebessert, Mund beweglich); Skelett und Einbau ins Level siehe unten**
- Auftrag vom 24.12.2026 nach der zweiten Fassung: Aussehen noch etwas weiter optimieren (gewählt: Rucksack, Fell und Farben, Gesicht, Hände und Füße), dann Mund bewegen, danach Skelette für beide Figuren und beide ins Level einbauen. Odette sitzt im Spiel im Rucksack (seine Entscheidung).
- Dritte Fassung: Hände, Füße und Ohren tragen jetzt Fell (eigene Stücke im Fellnetz, `tag`/`unwrap` in `bakery.py`, dunkel und kurz bemalt in `paint.py`); Fell feiner und weicher (Dichte 1650), etwas weniger rötlich, Beine und Schweif dunkler; Zähne kleiner; Blüte offen und zum Betrachter gedreht; Rucksack runder, feiner geflochten, dichter am Körper, Gurte breiter und dunkler; Schultern schmaler. Deckung der Umrisse 0,907.
- Mund: Formschlüssel `Mund_zu` auf `Marlo_Fell` und `Marlo_Mund` (`tools/blender/marlo/jaw.py`: Unterkiefer dreht 22° um eine Achse quer durch den Kopf, Zunge und untere Zähne gehen mit, obere Zähne fahren hinter die Schnauzenpolster). Im Spiel: `mouth_open` (0 = zu, 1 = offen wie gezeichnet) in `src/visual/otter_look.gd`. Knopf „Sprechen / Mund auf / Mund zu“ auf `/marlo/` und `/helden/` (`beak_button.gd` mit `property`). In beiden Renderern und im Browser geprüft. Bild: `docs/konzept/marlo_3d/mund.jpg`.
- Auftrag vom 24.12.2026: Marlo wie Odette 1:1 an die 2D-Vorlage (`docs/konzept/stil_otter_moor_entdecker.png`, Vorderansicht) angleichen, und zwar alles: Fellfarbe und Fell, Gesicht, Hut, Körper und Haltung.
- Gemessen statt geschätzt (Maßstab der Vorlage: 300 px = 1, Mitte bei x = 291 px, Boden bei y = 885 px):
  - `tools/tests/figur_ortho.tscn -- <ordner> marlo <name> <mitte_x> <mitte_z> <höhe>`: Bild gerade von vorn ohne Perspektive, liegt Punkt für Punkt auf dem Ausschnitt der Vorlage.
  - `tools/blender/marlo/vorlage_marlo.py <ordner>`: Deckung der Umrisse, Abweichung je Höhe, Vergleichsbilder. `vorschau_marlo.py`: Umriss in 4 Sekunden ohne Blender und Godot.
  - Im Prüfbild ohne Perspektive kann an scharfen Kanten ein einzelner gleißender Bildpunkt auftauchen (Bildschirm-Effekte von Godot); auf der Bühne mit normaler Kamera kommt er nicht vor (geprüft).
- Messwerte der zweiten Fassung: Deckung der Umrisse 0,903 (erste Fassung 0,687; dritte 0,907). Hutumriss bis auf 6 px (0,02) an der Vorlage, seine freie linke Körperseite von den Füßen bis zur Achsel bis auf 10 px; an der Schulter steht das Modell 27 px weiter außen. Farben im Prüfbild gegen die Vorlage: Stirn, Schulter, Brust und Hutkrone innerhalb von rund 10 %, Beine und Schweif noch etwas heller als gezeichnet.
- Was jetzt der Vorlage folgt:
  - Haltung: Kopf 11,5° zu seiner Linken gedreht und 0,03 zu seiner Rechten versetzt (`pose.py`), rechte Faust greift den Gurt vor der Brust, linke Hand in der Hüfte, Schweif schwingt an seiner rechten Seite nach vorn (`limbs.py`), Rucksack hängt rechts hinter dem Arm und ist oben zum Körper geneigt.
  - Gesicht: kleinere runde Augen mit dunkelbrauner Iris und kräftigem dunklem Rand (`face.rim`), Blick leicht zur Nase; kurze kräftige Brauen; schokobraune Nase mit Nasenlöchern; breites offenes Lachen mit Schnauzenpolstern, vier oberen und zwei unteren Zähnen, Zunge; helles Fell bis unter die Augen und über die Wangen; kleine Stirnlocke.
  - Hut: Schlapphut mit aufgeschlagener Vorderkrempe, die an den Seiten abfällt und hinten tief hängt; Krone 10° nach hinten geneigt; Unterseite dunkelbraun; großes Seerosenblatt vorn oben, kleines an seiner rechten Seite, Blüte am Band links.
  - Fell: kastanienbraun (`paint.FUR`), kürzer und feiner (0,026 lang, Dichte 1400), an Beinen und Schweif dunkler; Seil braungolden, Gurte dunkeloliv, Rucksack gedeckt graugrün.
- Bewusste Entscheidungen:
  - Der Hut ist ein eigenes Netz (`Marlo_Hut`) und wirft keinen Schatten (`no_shadow` in `material_slots.gd`): Sonst liegen Stirn und Augen im Dunkeln, die Vorlage zeigt das Gesicht hell. Zähne und Zunge (`Marlo_Mund`) ebenso, sonst liegt ein dunkler Fleck auf der Zunge.
  - Augen: Was vor der Augenöffnung liegt, ist auf 60 % zusammengeschoben (`flatter` in `build_marlo.py`): von vorn gleich, von der Seite steht das Auge weniger hervor.
  - Arme und Schweif werden für die Textur getrennt abgewickelt (`limbs.parts`, `bakery.unwrap`): Sonst fällt der Arm vor der Brust auf dieselbe Stelle der Textur (falsche Farbflecken). Der Bau meldet solche Flächen („Flächen mit falscher Texturstelle“, muss 0 sein).
  - Browser/Handy zeigen dunkle Töne dunkler: Für Marlo sind `simple_depth = 1.05` (Fell, `fur_shells.gd`) und `simple_gamma = 0.52` (Ausrüstung, `character_gear.gdshader`) gesetzt; Odette nutzt weiter die Vorgaben (1.42 und 0.72).
- Noch nicht wie die Vorlage / offen:
  - Rucksack: immer noch geometrischer als gezeichnet (Seitentasche mit Klappe statt weichem Beutel).
  - Die Rückansicht der Vorlage zeigt den Hut tiefer im Nacken sitzend (die drei Ansichten der Vorlage widersprechen sich dort, gebaut ist nach der Vorderansicht).
  - Im Browser wirkt das helle Fell etwas grünlicher als am PC.
  - `--neutral` (Kopf gerade, fürs Skelett) ist seit dem Umbau nicht neu gebaut und geprüft.
- Ansehen: https://ercan1987.github.io/cogwild/marlo/ (vereinfachte Browser-Fassung), am PC Startargument `-- --marlo`.
- Bauen: `python3 tools/blender/marlo/build_marlo.py` (ca. 2 min, `--schnell` 50 s mit kleiner Textur). `body.py` Kopf und Rumpf, `limbs.py` Arme, Hände, Füße, Schweif, `pose.py` Kopfdrehung, `cloth.py` Hut, `flora.py` Seerose, `pack.py` Rucksack, `details.py` Gurte/Seil/Pfeife/Augapfel, `face.py` Zähne/Schnurrhaare/Stirnlocke/Augenränder/Iris, `jaw.py` Kiefer, `paint.py` Fellfarben, `bakery.py` gemeinsame Bauschritte (abwickeln, backen, exportieren).
- Fell: `assets/shaders/fur.gdshader` + `src/visual/fur_shells.gd`. Figur: `scenes/characters/marlo_model.tscn` (Netze `Marlo_Fell` mit Händen, Füßen und Ohren, `_Haut`, `_Augen`, `_Zeug`, `_Hut`, `_Mund`). Bilder: `docs/konzept/marlo_3d/` (`vergleich_vorn.jpg`, `vergleich_kopf.jpg`, `ansichten.jpg`, `ansichten_browser.jpg`, `gesicht.jpg`, `mund.jpg`).

**Odette in 3D: achte Fassung, am 24.12.2026 freigegeben („Ok perfekt“). Schnabel öffnet sich und ist von beiden Seiten bemalt, Brille ausgemessen (kein Skelett, noch nicht im Spiel)**
- Rückmeldungen am 24.12.2026: 1. Fassung sah nicht aus wie das 2D-Konzept, 2. Fassung: Gesicht passt nicht, 3. Fassung: Schnabel passt noch nicht, Augen noch nicht ganz, 4. Fassung: Kopfform muss exakt der Vorlage entsprechen, 5. Fassung: Kopfform passt („super“), nur noch der Schnabel soll perfekt werden, 6. Fassung: Schnabel „sieht schon sehr gut aus“, ist so aber nicht benutzbar: er muss beim Sprechen, Picken und Fressen arbeiten; außerdem war die Brille nicht mehr zu sehen, 7. Fassung: „fast geschafft“, aber der Schnabel sah nur von ihrer rechten Seite gut aus, von links war er fast unsichtbar, weil dort die Bemalung fehlte – Ziel ist 1:1 wie die 2D-Vorlage. Danach ist Marlo dran (soll ebenfalls perfektioniert werden).
- Arbeitsweise seit der 4. Fassung (bitte beibehalten): nicht nach Augenmaß, sondern messen. Maße nie aus großen Bildern ohne Zahlenraster ablesen.
  - `python3 tools/blender/odette/vorlage_vorschau.py [ordner] [weit]` zeichnet Kopfform + Bemalung in 13 s ohne Blender/Godot aus der Kamera des Prüfbilds und legt sie über die Vorlage (`vorschau.png`: Vorlage | Vorschau | halb/halb).
  - `python3 tools/blender/odette/vorlage_vorschau.py umriss` gibt je Bildzeile aus, wie weit der Kopfumriss von der Vorlage abweicht (Tabellen `NEAR`, `FAR`, `CROWN` = in starken Vergrößerungen abgelesener Umriss der Vorlage).
  - `python3 tools/blender/odette/vorlage_abgreifen.py` wirft Linien der Vorlage (Kappenrand, Rand des Gesichtsfelds, Brauen) auf die Kopfform und gibt sie als Modellmaße aus: daraus stammen `BROWS`, `TOP`, `LOW` in `odette_paint.py`. Nach jeder Änderung der Kopfform neu abgreifen. Am Ende steht die Gegenprobe für Schnabel und Brille: Mundlinie, Nasenloch, Sommersprosse, Grübchen und Brillenringe des Modells im Bild gegen die Stellen der Vorlage.
  - `python3 tools/blender/odette/vorlage_messen.py` legt die Vorlage von vorn auf die Kopfform (`frontal.png`); `project()` rechnet Modellpunkte ins Vergleichsbild.
  - Echtes Prüfbild: `marlo_shot.tscn -- <ordner> odette konzept`. Vergleiche in `docs/konzept/odette_3d/`: `vergleich_umriss.jpg` (Umriss des Modells rot, Rand des Gesichtsfelds gelb auf der Vorlage), `vergleich_gesicht.jpg`, `vergleich_raster.jpg` (mit Raster, rechts halb/halb), `gesicht_vorn_seite.jpg`, `vergleich_konzept.jpg` (ganze Figur), `vergleich_schnabel.jpg` und `vergleich_brille.jpg` (vergrößert: Vorlage | Modell im selben Raster), `schnabel_offen.jpg` (zu, halb, offen aus fünf Blickwinkeln), `schnabel_beide_seiten.jpg` (rechte und linke Seite nebeneinander).
- Schnabel von beiden Seiten (8. Fassung, `odette_beak_paint.py`, `smirk()` in `odette_beak.py`):
  - Ursache: Die Vorderansicht der Vorlage zeigt ihre linke Schnabelseite fast ohne Strich (schiefes Lächeln), deshalb war links nichts gemalt und die Kante kaum geformt. In 3D fehlte dem Schnabel damit von links jede Zeichnung.
  - Jetzt läuft die Mundlinie auch links von der Hakenspitze bis ins Grübchen (eine Spur feiner als rechts, Tabelle `wide`), dazu Schatten unter der Schnabelkante, dunkle Stufe an der Hakenspitze, Flankenschatten und Nasenloch. Der Oberschnabel steht links etwas stärker über als zuvor (0,68 statt 0,5 der rechten Seite).
  - Ihre rechte Seite ist unverändert, alle Messwerte gelten weiter. Bewusste Abweichung von der Vorlage: Von vorn sieht man links jetzt einen feinen Strich, wo die Vorlage nur einen weichen Schatten zeigt.
- Schnabel arbeitet (7. Fassung, `odette_jaw.py` Kiefer, `odette_mouth.py` Mundhöhle):
  - Die Lächellinie ist als Spalt ins Netz geschnitten (`slit()`: Netz so verschieben, dass die Fuge eben liegt, dort teilen, Kanten trennen). Geschlossen ist das Aussehen unverändert, alle Messwerte der 6. Fassung gelten weiter.
  - Dahinter hängt das Netz `Odette_Mund`: Gaumen und Mundboden als zwei Schalen von den Lippen bis kurz vor das Kiefergelenk, dazu eine dicke Zunge. Geschlossen liegt alles mindestens 3 mm unter der Haut (der Bau prüft das und gibt es aus).
  - Geöffnet wird über den Formschlüssel `Schnabel_auf` auf `Odette_Fell` und `Odette_Mund`: Unterkiefer dreht 34° um ein Gelenk 9 cm hinter den Mundwinkeln (`HINGE`, `GAPE`), die Mundwinkel halten, die Haut bis unter das Kinn geht weich mit (`follow()`). Dieselben Gewichte kann später ein Kieferknochen übernehmen.
  - In Godot: `BirdLook.beak_open` (0 = zu, 1 = weit offen), animierbar für Sprechen, Picken, Fressen. Auf der Bühne zeigt der Knopf „Sprechen / Schnabel auf / Schnabel zu“ (`src/visual/beak_button.gd`) die Bewegung. Prüfbild mit `offen` oder `halb` als Zusatzwort.
  - Export: Formschlüssel gehen nur mit, wenn der Exporter keine Modifikatoren anwendet (`export(..., apply=False)` in `bakery.py`).
  - Grenzen: nur dieser eine Formschlüssel (noch keine Mundformen für einzelne Laute); genau von der Seite sieht man bei offenem Schnabel vorn unter der Hakenspitze hindurch.
- Brille (7. Fassung, `odette_glasses.py`): Ringe waren mit 1,9 mm Draht kaum zu sehen und links 2 cm zu hoch. Jetzt 3,2 mm, als ebene Ellipsen vor den Augen, Mitte und Größe an der Vorlage ausgemessen (`RIMS`): Abstand im Prüfbild höchstens 3 Bildpunkte. Ihr linker Ring sitzt wie gezeichnet tiefer und weiter außen.
- Schnabel (6. Fassung, `odette_beak.py` Form, `odette_beak_paint.py` Farbe):
  - Erkenntnis: Der Schnabel der Vorlage ist kein schmaler Haken wie eine Nase, sondern eine breite, kurze Kuppel (Papagei), und die Lächellinie IST seine Schneide, also die Unterkante des Oberschnabels. Vorher war die Linie nur aufgemalt.
  - Gebaut als Vorsprung der Gesichtsfläche (`offset()`, `Pushed` in `odette_body.py`), nicht als eigenes Teil: keine Naht, Augen und Kopfumriss bleiben unberührt. Oberschnabel = Kuppel aus `CULMEN` (Vorsprung des Firsts) und `SPAN` (halbe Breite), Schneide = `EDGE_R`/`EDGE_L`, Unterschnabel hängt zurückgesetzt an der geglätteten Schneide (`soft_edge`), an der Hakenspitze steht der Oberschnabel am weitesten über.
  - Die rechte Hälfte der Schneide ist an 15 Bildpunkten der Vorlage abgegriffen; die Tiefe des Firsts folgt der Lage des Glanzstreifens in der Vorderansicht. Die Vorderansicht hat Vorrang: das Dreiviertelbild der Vorlage zeigt einen tieferen Schnabel, die Blätter widersprechen sich dort.
  - Farbe: hell wie das Gesicht, ihre rechte Flanke liegt im Schatten, dunkelste Stelle ist die Stufe an der Hakenspitze, ihr rechter Mundwinkel endet in einem Tupfer, links nur ein weicher Formschatten und das Grübchen. Nasenloch, Sommersprosse und Grübchen sitzen an den gemessenen Stellen (`NOSTRIL`, `FRECKLE`, `DIMPLE`).
  - Erreichte Deckung (707er-Rahmen): Mundlinie an allen 15 Messpunkten höchstens 1 Bildpunkt daneben, Nasenloch, Sommersprosse und Grübchen auf den Bildpunkt. Kopfumriss unverändert.
  - Offen: Von der Seite ist der Schnabel kurz und rund (Wellensittich). Ein längerer Haken würde die Vorderansicht verschieben.
- Was die Messung der Kopfform ergeben hat (5. Fassung):
  - Der Kopf war im Verhältnis zum Körper um den Faktor 1,158 zu groß. Er ist in den Maßen des Gesichtsausschnitts gebaut (dort gelten alle Messwerkzeuge) und wird beim Aufstellen auf 0,8633 verkleinert (`odette_scale.py`, `attitude()` in `build_odette.py`). Das Prüfbild gleicht das mit der Kamera aus (`marlo_shot.gd`), damit Vorlage und Bild deckungsgleich bleiben.
  - Form: hohe, breite Stirn, die vorn sitzt (dadurch läuft der Scheitel auf ihrer rechten Seite schräg, auf der linken rund aus), volle Wangen, Kiefer läuft schmal zum Kinn, darunter ein Stück freier Hals, im Nacken ein Gefiederkragen. Werte in `face()` in `odette_body.py`.
  - Fehler gefunden: Das Rechenfeld des alten Schnabels reichte unsichtbar bis an die Schläfen und blähte dort den Kopf um bis zu 2 cm auf (mit dem neuen Schnabel der 6. Fassung entfallen).
  - Übergänge im Gesicht sind krümmungsstetig (`melt`, `dish`), damit im glatten Gesicht keine Kanten stehen.
  - Gesichtsfeld: Kappenrand mit Spitze, über ihrer rechten Braue ein heller Streifen, die linke (hochgezogene) Braue liegt direkt am Kappenrand und reicht bis zum Umriss. Ihre rechte Seite: Gefieder fällt schräg über Kieferwinkel und Hals. Ihre linke Seite: hell bis an den Umriss (die Vorlage zeigt es so).
  - Tuch sitzt tiefer (Oberkante seitlich bei 1,21) und liegt hinten am Hals an; Federn des Umhangs weichen dem Tuch aus (`below()` in `odette_feathers.py`).
  - Erreichte Deckung im Prüfbild (Vorlage 424 px breit, verglichen bei 707 px): Umriss im Mittel 2 bis 3 Bildpunkte, höchstens 6 daneben.
- Was die Messung der Augen ergeben hat (4. Fassung, steht als Werte oben in `odette_body.py`, `odette_paint.py`, `odette_dress.py`):
  - Kopf 4° geneigt (`POSE`).
  - Augen: groß und rund, oben vom schweren Lid gerade abgeschnitten (`LID`, `TOP`/`LOW`), Iris füllt die Öffnung fast aus, Seitenblick zur Kamera (`TOE`, `LOOK`), breiter Lidstrich mit Schwung, malvenfarbenes Lid bis zur Lidfalte.
  - Schiefes Lächeln: ihr rechter Mundwinkel höher und kräftig gezeichnet, links nur ein Grübchen.
  - Die Mundlinie wird beim Bemalen auf das tatsächliche Netz gelegt, sonst reißt sie ab oder verschmiert von der Seite.
- Noch nicht an der Vorlage ausgemessen: die Haube (Federschopf). In der Vorlage setzt sie weiter vorn an und fällt mit langen Federn an ihrer rechten Kopfseite herab.
- Bühnenlicht kommt jetzt wie auf dem Konzeptblatt von rechts oben (`figuren_buehne.tscn`, gilt auch für Marlo).
- Ansehen: https://ercan1987.github.io/cogwild/odette/ (linker Knopf wechselt die Haltung, rechter bewegt den Schnabel), beide zusammen: https://ercan1987.github.io/cogwild/helden/. Am PC `-- --odette` bzw. `-- --helden`.
- Bauen: `python3 tools/blender/odette/build_odette.py` (ca. 3 min, `--schnell` 2 min; `--neutral` ohne Kopfneigung fürs Skelett). `odette_body.py` Kopf/Rumpf aus einem Guss, `odette_beak.py` + `odette_beak_paint.py` Schnabel und Mundlinie, `odette_jaw.py` + `odette_mouth.py` Kiefer, Mundhöhle und Zunge, `odette_glasses.py` Brille, `odette_scale.py` Maßstab Kopf/Körper, `odette_paint.py` Gesicht (Lidschatten, Brauen, Lächeln), `odette_feathers.py` Haube, Ärmel, Umhang, Flügel, Schleppe, `odette_dress.py` Schaltuch, Broschen, Wimpern.
- Merkmale, die stimmen müssen: glattes Gesicht, breiter kurzer Schnabel mit Hakenspitze, dessen Schneide das schiefe geschlossene Lächeln ist, große runde Augen unter schwerem Lid mit Seitenblick, pflaumenfarbene Kappe mit Spitze, Haube fällt nach hinten rechts, Farben gedeckt.
- Drei Haltungen als fertige Netze: `Odette_Steht` (Hüfte), `Odette_Zeigt` (Umhang + erhobener Flügel), `Odette_Fliegt`; Umschalten über `pose` in `src/visual/bird_look.gd`.
- Federn: `assets/shaders/feather.gdshader`. Figur: `scenes/characters/odette_model.tscn`. Vorlagen: `docs/konzept/odette/`, Bilder: `docs/konzept/odette_3d/`.
- Größe: rund 1,76 m bis zum Scheitel, Marlo rund 2,3 m (2,6 m mit Hut).

**Gemeinsam**
- Bühne: `scenes/characters/figuren_buehne.tscn`, davon abgeleitet `marlo_`, `odette_`, `helden_buehne.tscn`. Prüfbilder: `tools/tests/marlo_shot.tscn -- <ordner> <marlo|odette|helden> [zeigt|fliegt] [konzept]` (`konzept` = heller Hintergrund und Blickwinkel des Konzeptblatts) (vulkan = PC, opengl3 = Browser).
- Materialien der Modellteile setzt `src/visual/material_slots.gd`; dort auch `no_shadow` für Netze, die keinen Schatten werfen sollen. Nicht als Änderung an den Unterknoten der .glb speichern: das geht beim Export verloren (Textlisten in abgeleiteten Szenen ebenso). Den Web-Build immer im Browser testen.
- Browser-Renderer: `discard` an Federn erzeugt helle Pünktchen, deshalb dort abgeschaltet; dunkle Punktfarben werden im Shader aufgehellt.

**Skelett, Animationen und Einbau ins Level (24.12.2026, erste Fassung, im Spiel)**
- Stand: Marlo mit Odette im Rucksack ist die Spielfigur in allen Leveln (`scenes/player/player.tscn`, Knoten `Visual/Body/Model`, Maßstab 0,7). Rusty & Pip sind dort ersetzt; `assets/models/chars/rusty_pip.glb` liegt noch im Repo, wird aber nicht mehr benutzt. Level-Dateien sind unberührt.
- Die Bühnen-Modelle (`marlo.glb`, `odette.glb`) bleiben, wie sie freigegeben bzw. gezeigt sind. Fürs Spiel gibt es ein eigenes Duo-Modell mit einem Skelett und einem AnimationPlayer: `assets/models/helden/helden.glb` (PC, rund 271.000 Dreiecke ohne Fellschichten) und `helden_leicht.glb` (Browser/Handy, rund 66.600 Dreiecke).
- Bauen (in dieser Reihenfolge):
  1. `python3 tools/blender/marlo/build_marlo.py --spiel` (ca. 3 min): Marlo in Spielhaltung nach `assets/models/marlo/marlo_spiel.glb` (+ `marlo_spiel_fell.png`, `marlo_spiel_fellkarte.png`). Kopf gerade, Blick geradeaus, Arme frei neben dem Körper, Schweif mittig nach hinten, Rucksack mittig und oben offen, Hutkrempe hinten angehoben (damit Odette Platz hat). Grund: In der Vorlagen-Haltung sind Faust und Hand mit dem Körper verwachsen, das lässt sich nicht bewegen.
  2. `python3 tools/blender/helden/build_helden.py` (ca. 10 s): lädt `marlo_spiel.glb` und `odette.glb`, setzt Odette auf 60 % verkleinert in den Rucksack (Oberkörper, Kopf, Flügel; Beine und Schleppe entfallen), baut das Skelett (`rig.py`), rechnet die Gewichte aus der Form der Körperteile (`rig.soft`, höchstens vier Knochen je Punkt), schreibt die 18 Animationen (`anims.py`) und beide Modelle (`light.py` dünnt für Browser/Handy aus; Formschlüssel und Gewichte bleiben erhalten).
- Skelett (24 Knochen): `root`, `hips`, `chest`, `head`, `arm_l/r`, `fore_l/r`, `hand_l/r`, `leg_l/r`, `foot_l/r`, `tail`, `tail2`, `tail3`, `pack`, Odette: `od_body`, `od_head`, `od_wing_l/r`, `od_tip_l/r`. Das Modell blickt nach +Y (im Spiel -Z) wie das alte Modell.
- Animationen (Namen wie in `src/player/player_animator.gd`): Idle, Run, Jump, Fall, Flutter, Salto, Claw, Roll, Peck, Pound, Cheer, Hurt, Swim, Dive, Ram, Climb, Slide, Hang. Odette: sitzt mit angelegten Flügeln (Flügel per Knochen auf 30 % verkleinert, sonst ragen sie durch den Korb), steigt beim Flattern und Jubeln aus dem Korb und breitet die Flügel aus, beugt sich beim Picken an seiner rechten Seite nach vorn.
- Im Spiel: `scenes/characters/helden_spiel.tscn` mit `src/visual/duo_look.gd` (`DuoLook`): holt je nach Renderer das volle oder das leichte Modell als Kind „Modell“, `mouth_open` (Marlo, Vorgabe 0,2) und `beak_open` (Odette) über die Formschlüssel `Mund_zu` und `Schnabel_auf`. Fell: Marlo 28 Schichten am PC, 3 im Browser; Odette 16 am PC, keine im Browser.
- Fehler unterwegs, behoben: Neben Marlos linkem Auge lag in Spielhaltung ein dunkler Fleck (die Augenhöhle fiel beim Abwickeln auf dieselbe Stelle der Textur wie die Schläfe). Die Augenhöhlen werden jetzt getrennt abgewickelt (`face.socket`, Nummer 7 in `build_marlo.py`); der Bau meldet wieder 0 Flächen mit falscher Texturstelle, auch für die Bühnen-Haltung (dort nur gebaut und geprüft, das freigegebene `marlo.glb` ist unverändert).
- Geprüft: alle 18 Animationen einzeln gerendert (`tools/tests/duo_shots.tscn -- <ordner> [gesicht] [Animation ...]`); im Level Stehen, Laufen, Sprung, Flattern und Krallenhieb mit der Spielkamera (`tools/tests/duo_level_shots.tscn -- <ordner> [trainingsplatz|klapperklippen|moorprobe]`, meldet die laufende Animation) am PC-Renderer (Übungsplatz) und am Browser-Renderer (Welt 1); `compile_check` 0 Fehler; Web-Build im Browser ohne Bildschirm: Welt 1 und Übungsplatz laden ohne Fehlermeldung, Laufen und Springen gehen (Sprunghöhe 2,21 m), `/helden/` unverändert.
- Nicht geprüft / offen:
  - Die Animationen sind eine erste Fassung (Posen von Hand gesetzt, keine Feinarbeit an Gewicht, Nachschwingen, Gesicht). Schwimmen, Tauchen, Klettern, Rutschen, Seilbahn und Treffer sind nur als Einzelbild geprüft, nicht im Level.
  - Bildrate auf einem echten Handy ist nicht gemessen. Budget für Browser/Handy laut CLAUDE.md: 60.000 Dreiecke fürs ganze Bild; das Duo allein braucht dort rund 66.600 plus drei Fellschichten (zusammen rund 97.500). Für das Budget braucht es ein eigens gebautes sparsames Modell.
  - Im Spiel bewegt sich Marlos Mund noch nicht von selbst (kein Sprechen im Dialog, kein Ausdruck je Animation).
  - Odette hat allein (Bühne, später als eigene Figur) weiterhin kein Skelett.
  - Dialogtexte (`data/dialogues.csv`, 80 Zeilen), Spec und CLAUDE.md nennen noch Rusty und Pip.
- Bilder: `docs/konzept/helden_3d/` (`animationen_vorn.jpg`, `animationen_hinten.jpg`, `im_level.jpg` oben PC, unten Browser-Fassung, `gesicht_spiel.jpg`, `leicht_browser.jpg`).

**Als Nächstes**
- Rückmeldung zu Duo und Animationen im Level abwarten, dann Animationen verfeinern (Mund und Schnabel je Animation, Sprechen im Dialog).
- Sparsames Modell für Browser/Handy, das ins Budget passt.
- Moves neu zuordnen (bisher auf Rusty & Pip bzw. die Libelle geschrieben), danach Spec, CLAUDE.md und Dialoge anpassen.

**Offen**
- Entschieden am 24.12.2026: Odette sitzt im Spiel in Marlos Rucksack (der frühere Vorschlag, sie nie in den Rucksack zu setzen, ist damit vom Tisch).

**Andere Varianten (Canva):** A `MAHelp2BsaQ`, B `MAHel6JBNAE`, C `MAHel3-QPjQ`.
Konzept-Dokument: https://claude.ai/artifact/QjqJMuboLFfQavd1HKxB4B
