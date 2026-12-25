# Level-Grafik – aktueller Stand (25.12.2026)

Zu Beginn eines Chats zur Level-Grafik zuerst lesen. Figuren: `docs/FIGUREN_STAND.md`.

**Auftrag**
- 25.12.2026, nach den Animationen: „Danach müssen wir uns um die Level-Grafik kümmern.“
- Ziel seit dem Wechsel des Grafikstils: sehr ähnlich zu New Super Lucky's Tale, im Stil des Blatts „The Moor Explorers“ (`docs/konzept/stil_otter_moor_entdecker.png`). PC steht im Vordergrund, Browser und Handy sind die vereinfachte Fassung.

**Entschieden (25.12.2026, per Auswahlkarte)**
- Einstieg: erst 2D-Konzeptbilder der Umgebung, dann 3D – dieselbe Reihenfolge wie bei den Figuren.
- Erste Umgebung: Klapperklippen (Welt 1).

**Bestandsaufnahme (Welt 1 in der PC-Fassung, Bild `docs/konzept/level/welt1_heute_pc.jpg`)**
- Formen: kantige Blöcke, gebaut für den früheren N64-Look mit höchstens 60.000 Dreiecken im Bild (Generatoren `tools/blender/build_island.py`, `island_mesh.py`, `kit_terrain.py`, `kit_props.py`, `build_landmarks*.py`).
- Flächen: nur Farbe je Eckpunkt mit `assets/shaders/vertex_toon.gdshader`, keine Texturen; Sand und Gras verlaufen verwaschen ineinander.
- Bewuchs: kein Gras, kaum Büsche, Palmen aus Brettern.
- Licht: blass, grauer Himmel, kein Dunst, keine Tiefe.
- Marlo und Odette (Fell, Stoff, weiches Licht) passen nicht mehr in diese Welt.
- Nebenbefund: Die Figur braucht am PC mit allen Fellschichten rund 5 Millionen Dreiecke im Bild (gemessen mit `tools/tests/kk_views.tscn`). Das gehört mit ins Budget, wenn die Welt dichter wird.

**Konzeptbilder Klapperklippen (25.12.2026, mit Canva erzeugt, Titelbild `MAHemRbK5iI` als Stilvorlage)**
- A „Heller Bilderbuch-Tag“: Mittagssonne, klare satte Farben, türkises Wasser – Canva-Bild `MAHesr5oO7k`, `docs/konzept/level/klapperklippen_a.jpg`.
- B „Goldene Stunde“: tiefe Abendsonne, lange Schatten, Dunst, Laternen – Canva-Bild `MAHestCeKp0`, `docs/konzept/level/klapperklippen_b.jpg`.
- C „Uhrwerk-Klippen“: wie A, aber der Fels steckt voller Zahnräder, Gerüste, Rohre und Wasserräder – Canva-Bild `MAHesso9aRc`, `docs/konzept/level/klapperklippen_c.jpg`.
- Alle drei in einem Canva-Dokument: Design `DAHesgz_l6I`, https://canva.link/tk79iqwnwuaoewy
- Alle zeigen dieselben Orte des Levels (Ankunftsstrand mit Uhrwerk-Boot, Klapperfels mit Wendelpfad, Wasserfall und See, Riesenbaum mit Baumhaus, Windmühle, Muschelhafen mit Kran und Leuchtturm, schwebende Inseln mit Seil) aus Sicht der Spielkamera hinter Marlo.
- Die Bilder geben Stil und Stimmung vor, nicht den Grundriss: Wege, Sprungweiten und Rätsel der Level bleiben.

**Entschieden (25.12.2026): Vorlage A „Heller Bilderbuch-Tag“** („A bitte“).

**Seine Rückmeldung vom Handy (25.12.2026) und die vierte Fassung**
- Er: Im Browser läuft es am Handy sehr flüssig. Die Grafik gefällt ihm, soll aber weiter ausgearbeitet werden: cartooniger, mehr Details, stellenweise wirkt sie noch sehr vereinfacht. Man kann durch viele Sachen durchlaufen. Die Sammelobjekte sind nicht groß und eindeutig genug und gehen in der Grafik unter.
- Fest statt durchlässig: Palmenstämme, beide Boote, Laternen, Pfosten der Zäune, Geländer und Brücken, der ganze Steg mit Pfählen, Kran, Kisten und Fässern, Turmhütte, Wegweiser, Willkommenspfähle und Schatzkiste haben Stoßflächen. Beim Bauen markiert `b.solid = True` alles, was fest sein soll; das landet im Netz `Hart-colonly`. Bewuchs (Gras, Farne, Büsche, Pilze, große Blätter) bleibt durchlässig.
- Sammelobjekte: Die Gold-Zahnräder sind jetzt echte Sammelobjekte (`src/gameplay/cog_pickups.gd` setzt an jede Stelle ein `Collectible` der Art Schraube, der Zähler im HUD läuft mit). Aussehen: 1,6-mal so groß (gut 1 m Durchmesser), leuchten aus sich heraus (`pickup.gdshader`), dunkle Kontur (`pickup_outline.gdshader`), am PC dazu ein Strahlenschein (`pickup_glow.gdshader`).
- Cartooniger: Comic-Licht in zwei weichen Stufen mit hellem Rand für Fels, Gras, Sand, Requisiten und Laub (`assets/shaders/toon.gdshaderinc`); Mühle, Leuchtturm und Turmhütte stehen schief (`b.lean`), die Mühle ist bauchiger, Dächer stehen weiter über; dickere Palmenstämme.
- Mehr Detail: gemalte Muster je Baustoff auf allen Requisiten (Holzmaserung, Mauerwerk, Dachschindeln – der Baustoff steht im vierten Farbkanal, `painted_prop.gdshader`; neue Textur `schindel_farbe.png` aus `texturen.py`); Willkommensbogen mit Wimpelketten am Wegbeginn, Wimpel an Steg, Turmhütte und Baumhaus, zwei Wegweiser; Fliegenpilze, runde Büsche und Seesterne im Bewuchs; die Browser-Fassung hat jetzt Palmwedel mit Fiederblättern und Blattbüschel an der Baumkrone.

**Seine zweite Rückmeldung (25.12.2026) und die fünfte Fassung**
- Er: Man kann noch durch viele Sachen durchlaufen oder durchfallen. Es gibt zu wenig Effekte, z. B. wenn man ins Wasser fällt. Bewegung und Steuerung fühlen sich noch nicht perfekt smooth und modern an, eher 20 Jahre alt.
- Steuerung (gilt für das ganze Spiel, nicht nur die Probe): Lenken im Bogen – die Laufrichtung dreht sich zur Eingabe, ohne dass die Figur in Kurven Tempo verliert (`PlayerMotor.steer_to`, Werte `steer_rate`, `steer_min_speed` in `MovementConfig`); nach dem Wende-Rutscher sofortiger Antritt in die neue Richtung (`skid_push` 0,65). Kamera: Mitdrehen setzt nach 0,5 s statt 1,2 s ein, weich an- und auslaufend, weiter höchstens 60°/s; bei Tempo weitet sich der Blick um bis zu 5° (`CameraConfig`: `auto_follow_delay`, `auto_follow_ease`, `speed_fov_*`). Die Kennwerte aus `CLAUDE.md` (Tempo, Beschleunigung, Sprung, Gnadenzeiten, Rutscher bei 150°/5,5 m/s/0,18 s) sind unverändert; `phase1_check`, `phase3a_check` und `phase3b_check` laufen weiter durch.
- Effekte (nur in der Probe eingehängt, Knoten „Effekte“ und „Stimmungseffekte“): `src/visual/player_fx.gd` – Platschen mit Tropfen, Gischt und zwei Ringen beim Eintauchen (größer bei hartem Aufprall, dann wackelt die Kamera kurz), Ringe beim Schwimmen und Waten, Tropfen beim Auftauchen, Staub beim Abspringen und Landen, Kamerawackeln ab 3,5 m Fallhöhe. `src/visual/ambient_fx.gd` – Sprühnebel am Wasserfall, treibende Flusen um die Figur. Baukasten `src/visual/fx_kit.gd`, Ring-Shader `ripple_ring.gdshader`. Töne dazu gibt es noch nicht.
- Fest: Seile und Pfosten aller Zäune und Geländer (Weg, Wendelpfad, Treppe, Baumhaus, Brücken), Wegweiser-Bretter, Dach und Geländer des Baumhauses, Umgang der Mühle, Umgang, Laterne und Dach des Leuchtturms, die großen Turmräder, die Baumkrone (man kann darauf stehen). Der Teich ist jetzt eine Mulde mit eigenem Wasser (`Teichwasser`): Man watet hinein, statt über die Wasserfläche zu laufen. Die Brücke vom Hügel beginnt weiter weg von der Mühle (vorher nur 0,7 m Platz).

**Seine dritte Rückmeldung (25.12.2026) und die sechste Fassung**
- Er: „Es sieht alles noch viel zu brav aus vom Leveldesign. Alle Ebenen scheinen flach zu sein. Es muss chaotisch aussehen, so wie es in solch einer Welt eben aussehen würde. Sonst wirkt es sehr künstlich.“ Dazu: Standard-Attacke des Otters als Drei- oder Vierfach-Kombo wie bei Donkey Kong mit vergrößerten Armen und Beinen; bei den Attacken des Vogels soll Odette richtig zum Vorschein kommen und deutlich größer sein (beides steht in `docs/FIGUREN_STAND.md`).
- Grundsatz seitdem: Keine Fläche ist eben, keine Kante gerade, nichts steht im Lot. Die Wege bleiben begehbar, daneben darf es wild sein.
- Boden (`probe_plan.relief`): lange Wellen überall (auf dem Weg abgeschwächt), abseits des Wegs Hügel und Senken von gut 10 m Breite und bis über 1 m Höhe, dazu Schollen auf verschiedener Höhe mit Stufen von etwa 1,5 m. Der Weg liegt dadurch stellenweise in einer Mulde oder auf einem Rücken. Ruhig bleibt es am Riesenbaum und an der Mühle; am Teich und am Wasserfall liegt der Boden fest (`quiet`). Gemessen an Land ohne Wände: mittlere Neigung 14 Grad, nur noch ein Fünftel der Fläche flacher als 3 Grad.
- Geröllhänge (`probe_plan.scree`, Wert `SCREE`): An großen Flecken der Kanten von Terrassen und Hügel ist die Wand eingestürzt und läuft als Felshang aus. Sichtbarer Fels (`gelaende.body`) und Lauffläche (`plan.ground`) rechnen den Hang mit derselben Formel. Nicht am Weg, an den Rampen, am Teich, an den gebauten Orten, am Felsturm und an der Landbrücke.
- Felszähne: 8 schlanke, mehrere Meter hohe, schiefe Klötze zwischen den 32 Brocken (`land_rocks`). Dünen und Mulden im Sand. Die Turmwand hat zusätzliche Vorsprünge (`tower_bumps`; der Wendelpfad folgt ihr). Wegplatten liegen verdreht, verrutscht und leicht gekippt, Zaunpfosten stehen schief.
- Durcheinander (`orte.clutter`, alles fest): Treibholz und gekippte Kisten am Strand, stehende und umgestürzte Steinsäulen, 7 alte Zahnräder, die halb im Boden stecken.
- Browser-Fassung: Brocken haben dort ein eigenes sparsames Netz (80 Dreiecke je Brocken) statt ausgedünnt zu werden; Fels, Gras, Sand und Wasser sind etwas gröber, damit das Budget hält.
- Bild: `docs/konzept/level/grafikprobe_gelaende.jpg` (PC: Blick der Vorlage, von oben, Westseite; unten rechts die Browser-Fassung von oben). Die älteren Bilder `grafikprobe_pc.jpg`, `_orte.jpg`, `_browser.jpg` und `_vergleich.jpg` zeigen das Gelände vor dieser Fassung.

**Seine vierte Rückmeldung (25.12.2026) und die siebte Fassung**
- Er: „Es soll noch rauer werden in Bezug auf die Level-Topologie. Wirkt alles sehr flach. Bei einigen Objekten fehlen anscheinend die Texturen oder sind durchsichtig. Die Schlaganimationen sehen gut aus, werden aber extrem schnell abgespielt. Dem Level fehlt es an Liebe“ – gemeint: Liebe zum Detail.
- Entschieden per Auswahlkarte: Das Budget der Handy- und Browser-Fassung steigt von 60.000 auf 120.000 Dreiecke für die Umgebung (steht in `CLAUDE.md`). Die Grenze von 120 Zeichenaufrufen bleibt.
- Ohne Textur oder mit Durchblick – gefunden in der Browser-Fassung aus der Nähe: (1) Die Sammelräder waren dort ein Ring mit vier losen Speichenstummeln ohne Nabe, man sah hindurch → jetzt das volle Rad mit Nabe wie am PC (`cog(..., full=True)`). (2) Die schwebenden Inseln hatten eine einfarbige grüne Platte → eigenes Netz `Inselgras` mit dem Gras-Material des Geländes, dazu Gras und Blumen obendrauf. (3) Die Steinsäulen waren glatte helle Klötze → Säulen aus Trommeln mit Rillen, bemoostem Fuß, Kapitell oder abgebrochener Trommel daneben (`orte.column`). (4) Palmenstämme waren einfarbig → dunkle Ringe.
- Gelände, Grundsatz: nicht mehr zwei Ebenen mit Buckeln, sondern viele Höhen mit sichtbarem Fels. Neu: 15 Kuppen (`probe_plan.MESAS`, Felsstufen mit eigenem Grasdach, 1,2 bis 2,1 m hoch, teils mit zweiter Stufe bis 3,9 m; auf jeder zweiten liegt ein Sammelrad), ein Felstor am Ende der Landbrücke, durch das der Weg führt (`GATES`), zwei Felsplatten am Strand, 10 statt 8 Felszähne und höher (bis über 5 m). Der Weg selbst hat Buckel und Mulden bis 0,9 m (`path_waves`) und liegt mit Böschungen im Gelände. Der Blick vom Startpunkt auf den Weg bleibt frei (`START`).
- Liebe zum Detail (`tools/blender/umwelt/szenen.py`, Orte in `probe_plan.SITES`): Lagerfeuer mit Steinkreis, Kessel am Dreibein, Sitzstämmen und Rauch; Hängematte mit Kistentisch und Becher; Briefkasten am Wegbeginn; Gemüsegarten mit Lattenzaun, Beeten, Kürbissen, Vogelscheuche und Gießkanne; Wäscheleine mit Korb; Werkbank mit Bauplan, Hammer und Messingrädern; Rastplatz mit Bank, Picknickdecke und Laterne; Handkarren; Angel und Eimer am Steg; Aussichtsbank mit Fernrohr auf der Turmspitze; Laternen am Weg; Wasserrad am Teich, das sich dreht; Wimpelkette über dem Felstor; Kiesel am Wegrand. Dazu Schmetterlinge über den Blumen und Möwen am Himmel (`src/visual/flock.gd`, `assets/shaders/flock.gdshader`, je ein Zeichenaufruf).
- Handy- und Browser-Fassung mit dem neuen Budget: Fels, Gras, Sand, Wasser, Brocken und Wegplatten gut doppelt so fein, mehr Gras und Blumen. Schatten von Requisiten, Baumkrone, Inseln und Palmen sind dort jetzt in den Boden gemalt (`shade_casters` in `build_grafikprobe.py`) – vorher nur die des Geländes. Die Kontur der Sammelräder wird dort nur bis 26 m gezeichnet (`CogPickups.outline_range`), das spart Zeichenaufrufe.
- Bilder: `docs/konzept/level/grafikprobe_gelaende.jpg` (oben PC: Blick vom Start und von oben; unten Browser: Felstor und Westseite), `grafikprobe_szenen.jpg` (Wasserrad, Garten, Lagerfeuer am PC; Felsplatte am Strand im Browser).

**Seine fünfte Rückmeldung (25.12.2026): „fast spielbar“, Fels mit durchsichtiger Textur**
- Er: „Wenn du mir nun die Textur fixt, die bei einigen Felsen noch durchsichtig ist, dann ist das schon soweit fast spielbar.“
- Ursache (gefunden im Film eines Laufs mit der Spielkamera in der Browser-Fassung): kein Loch und keine Durchsicht, sondern ein grüner, streifiger Moos-Schleier über dem Steinmuster. `covered()` in `build_grafikprobe.py` wertete jeden Felspunkt als „direkt unter einer Grasdecke“, der innerhalb des Grundrisses eines Graskörpers lag – auch wenn er weit über dessen Decke aufragte. Betroffen war aller Fels, der aus einer Grasfläche herausragt: Kuppen, Felstor, Felszähne, Brocken an Land, Felsnadel und der ganze Felsturm. Der Fehler war älter, fiel aber erst mit den vielen neuen Felsen auf.
- Behoben: Nur Punkte unterhalb der Decke zählen. Aufragender Fels zeigt jetzt das volle Steinmuster, Moos bleibt als Band direkt unter den Graskanten und als Rand am Fuß. Der Fels ist dadurch auch heller (die Abdunklung „unter der Decke“ hing am selben Wert).
- Bild vorher/nachher: `docs/konzept/level/grafikprobe_fels_schleier.jpg` (Browser-Fassung, links vorher, rechts nachher). `grafikprobe_gelaende.jpg` zeigt den Stand danach.
- Geprüft: Hauptweg ohne Hänger (nur Farben geändert, Lauffläche gleich), Web-Build 20261225185918 lokal ohne Konsolenfehler. Es waren nicht die Stellen, die er meinte – siehe die sechste Rückmeldung.

**Seine sechste Rückmeldung (25.12.2026) mit vier Handy-Bildschirmfotos: „Es sind all diese kleineren Felsen und diese länglichen“**
- Der Moos-Schleier oben war ein echter Fehler, aber nicht der, den er meinte. Seine Bilder (Blick von schräg oben auf Strand, Steg und Weg) zeigen Brocken und Felszähne als hohle Schalen: nur ein Bogen ist zu sehen, durch den Rest sieht man den Boden.
- Ursache: `gelaende.blob()` legte seine Vierecke im Uhrzeigersinn an – alle Flächen zeigten nach innen (nachgerechnet: 0 von 77 nach außen). Das Fels-Material zeichnet nur Vorderseiten, also sah man von jedem Brocken die Innenseite der abgewandten Hälfte. Von der Seite fällt das kaum auf (gleicher Umriss), von oben sieht man hindurch. Der Fehler bestand seit der ersten Fassung; betroffen waren alle Brocken, alle Felszähne und auch die Steinplatten des Wegs (ebenfalls aus `blob`) – die waren bisher praktisch unsichtbar.
- Behoben: Umlaufsinn gedreht. Brocken und Felszähne sind massiv, der Weg hat jetzt sichtbare helle Trittsteine. Die Helligkeit stimmt nun auch (Oberseiten hell), vorher war sie verkehrt herum.
- Bild vorher/nachher aus seinen Blickwinkeln: `docs/konzept/level/grafikprobe_brocken.jpg` (Browser-Fassung, links vorher, rechts nachher: Strand, Steg, Weg).
- Geprüft: alle Flächen der fertigen Brocken zeigen nach außen (0 von 3.080 nach innen); Hauptweg ohne Hänger; Browser-Fassung unverändert im Budget (bis 103.900 Dreiecke für die Umgebung, 98 Zeichenaufrufe mit Figur); Web-Build 20261225192703 lokal ohne Konsolenfehler.
- Offen: Die Trittsteine stehen 5 bis 15 cm über der Lauffläche, die Füße sinken beim Gehen leicht ein. Lehre für die Prüfung: Ansichten von schräg oben gehören dazu – am Handy dreht er die Kamera dorthin.

**Grafikprobe (25.12.2026, siebte Fassung mit behobenem Fels – wartet auf seine Rückmeldung und auf die Freigabe für Welt 1)**
- Szene `scenes/levels/grafikprobe.tscn`, rund 52 × 44 m Land. Marlo und Odette laufen und schwimmen darin.
- Orte: Ankunftsstrand mit Boot und Laterne; Landbrücke mit Steinplattenweg; zwei Grasterrassen mit Teich und Wasserfall; Hügel mit Windmühle (Umgang, Schindelhaube, Flügel drehen sich); Felsnadel; Riesenbaum mit Baumhaus und Wendeltreppe; Hafensteg auf Pfählen mit Kran, Kisten, Fässern und festgemachtem Boot; Leuchtturm auf einem Felssockel an der Ostspitze; drei schwebende Inseln mit Hängebrücken und Schatzkiste; Felsturm mit drehenden Messingrädern, Ausguck und Wendelpfad; ferne Inseln.
- Wege (alle mit der echten Steuerung abgelaufen): Hauptweg 99 m vom Strand über Landbrücke, zwei Rampen und den Wendelpfad bis auf die Turmspitze (19 m). Wendeltreppe um den Riesenbaum bis auf die Plattform des Baumhauses. Hängebrücke vom Hügel neben der Mühle auf die oberste schwebende Insel, von dort über zwei weitere Brücken abwärts bis zur Insel mit der Schatzkiste über der Lagune.
- Aufruf: im Browser `/grafik/` (https://ercan1987.github.io/cogwild/grafik/), am PC mit dem Startargument `--grafik`. Die Seite heißt nicht „grafikprobe“, weil `boot.gd` bei „probe“ in der Adresse die Moorprobe startet.
- Bilder in `docs/konzept/level/`: `grafikprobe_vergleich.jpg` (Vorlage A über der PC-Fassung, gleicher Blick), `grafikprobe_pc.jpg`, `grafikprobe_orte.jpg`, `grafikprobe_browser.jpg`.
- An den Level-Dateien (`klapperklippen.tscn`, `kurbelhain.tscn`) wurde nichts geändert.

**So wird sie gebaut (alles aus Skripten, nichts von Hand)**
- `python3 tools/blender/umwelt/build_grafikprobe.py [gelaende] [pflanzen] [dinge]` schreibt nach `assets/models/grafikprobe/` je ein volles Modell für den PC und ein sparsames für Browser und Handy: `gelaende.glb` / `gelaende_leicht.glb`, `pflanzen.glb` / `pflanzen_leicht.glb`, `streuung.glb` / `streuung_leicht.glb`, `dinge.glb` / `dinge_leicht.glb`. Dauer: alles zusammen unter einer Minute.
- `probe_plan.py`: Grundriss als Funktionen von (x, y) – Küste, Sand, Graskörper mit Höhen, beide Rampen, Wendelpfad (`spiral`, `spiral_line`), Weg, Turm, Teich und die Lage aller Orte (`MILL`, `TREE`, `JETTY_A/B`, `LIGHT`, `FLOATERS`). Wer einen Ort verschiebt, ändert ihn nur hier.
- `gelaende.py`: Fels (3D-Skulptur mit zurückgesetzter Wand) und eine eigene, überhängende Grasdecke, Sand, Wasser, Wegplatten, Brocken und die Lauffläche (`Boden-colonly`). `pflanzen.py`: 15 Pflanzen und Kiesel. `streuung.py`: wo was wächst; an den gebauten Orten bleibt es frei (`plan.places`). `dinge.py`: Boot, Laterne, Pfosten mit Seil, Geländer am Wendelpfad, Zahnräder, Hütte, Wasserfall, Teich, ferne Inseln; der Schalter `dinge.LIGHT` baut alles mit weniger Seiten. `orte.py`: Windmühle, Riesenbaum mit Treppe (`stair_points`), Hafen, Leuchtturm, schwebende Inseln mit Brücken (`bridge_lines`), Schatzkiste, zusätzliche Gold-Zahnräder und alle Stoß- und Laufflächen (`Stoss-colonly`: Treppe und Brücken als glatte Rampen). `texturen.py` und `himmel.py`: gemalte Kacheltexturen und das Wolkenband nach `assets/textures/umwelt/`.
- Masken stehen als Punktfarbe in den Netzen (Fels: Helligkeit, Moos, Nässe; Wasser: Tiefe und Ufernähe; Pflanzen: gemalte Farbe + Windstärke; Requisiten: Farbe + Metall). Dadurch läuft alles in beiden Renderern gleich, ohne Tiefenbild.
- Vereinfachte Fassung ohne Schatten der Sonne: `build_grafikprobe.py` malt den Schlagschatten des Geländes in die Punktfarbe des sparsamen Geländes (`shadowed`, Sonnenrichtung `SUN` wie der Knoten „Sonne“ der Szene). Wer die Sonne dreht, baut das Gelände neu.
- Shader in `assets/shaders/`: `cliff_rock`, `grass_cap`, `beach_sand`, `shore_water`, `painted_sky`, `foliage`, `painted_prop`, `fall_band`. Der vorhandene `waterfall.gdshader` der Level bleibt, wie er ist.
- Skripte: `src/visual/renderer_model.gd` (volles oder sparsames Modell je Renderer), `src/visual/scatter.gd` (Bewuchs als MultiMesh aus den Streu-Punkten), `src/visual/spin_group.gd` (drehende Zahnräder und Mühlenflügel), `src/world/level_look.gd` (Licht der vereinfachten Fassung; in der Probe steht `simple_shadows` auf aus). `src/core/device_profile.gd` lässt Umgebungen mit dem Merkmal `fertiger_look` unangetastet.
- Prüfen: `tools/tests/grafik_views.tscn` (feste Ansichten als Bilder, zählt Dreiecke und Zeichenaufrufe; „vorlage“ = Blick des Konzeptbilds), `tools/tests/grafik_lauf.tscn` (steuert die Figur über die Eingabe eine Punktfolge entlang und meldet Hänger; mit `--write-movie` entsteht ein Film des Laufs), `tools/tests/grafik_walk.tscn` (setzt die Figur an Stellen ab und meldet Höhe und Zustand).

**Gemessen (25.12.2026, siebte Fassung)**
- Lauftests mit der echten Steuerung (Wegpunkte aus `tools/tests/grafik_routen.py`): Hauptweg bis auf die Turmspitze in 13,9 s ohne Hänger, 22 Sammelräder; Wendeltreppe und die drei Hängebrücken ohne Hänger. Steilste Stelle des Wegs im Plan: 0,54 m je Meter.
- Abgesetzt: im Teich watet die Figur; auf dem Felstor (5,75 und 5,24 m), dem Stufenfels (9,89 m), den Felsplatten am Strand und an Lagerfeuer und Hängematte steht sie.
- Browser/Handy, Umgebung allein: 86.600 bis 104.300 Dreiecke im Bild, 27 bis 81 Zeichenaufrufe. Mit Figur im dichtesten Blick 189.500 Dreiecke und 98 Zeichenaufrufe (Budget: 120.000 für die Umgebung, 120 Aufrufe) – eingehalten.
- PC: 2,3 bis 2,9 Mio. Dreiecke ohne Figur, 69 bis 200 Zeichenaufrufe.
- Prüfläufe ohne Fehlschlag: `compile_check`, `phase1_check`, `phase3a_check`, `phase3b_check`, `phase3c_check`, `phase3e_check`, `m0_check`. In `phase3e_check` wartet der Test nach einem Hieb jetzt 0,65 s statt 0,35 s (der Hieb dauert länger).
- Web-Build 20261225173432 lokal im Browser geladen: `/grafik/` (mit vier Angriffen und einem Lauf durch das Felstor) und Welt 1 ohne Konsolenfehler. `index.pck` 58,5 MB.
- Bauzeit aller Modelle: rund 5 Minuten (vorher 1,5) – der Plan rechnet jetzt 20 Felskörper und das Auf und Ab des Wegs.
- Nicht geprüft: Bildrate – auch nicht, ob sein Handy die doppelte Menge an Dreiecken weiter flüssig schafft; die Kamera zwischen den neuen Felsen (kein Film dieser Fassung); ob jede Kuppe ohne Hilfe zu erspringen ist (gebaut auf höchstens 2,1 m bei 2,2 m Sprunghöhe, nicht einzeln getestet); Schmetterlinge, Möwen und Rauch nur als Standbild gesehen, nicht in Bewegung.

**Gemessen (25.12.2026, sechste Fassung)**
- Lauftests mit der echten Steuerung, Wegpunkte neu aus dem Plan erzeugt: Hauptweg bis auf die Turmspitze in 14,6 s ohne Hänger, 22 Sammelräder eingesammelt; Wendeltreppe am Riesenbaum und die drei Hängebrücken ohne Hänger. Steilste Stelle des Wegs im Plan: 0,57 m Anstieg je Meter (30 Grad).
- Abgesetzt: im Teich watet die Figur (Höhe 1,75), auf Wiesen, Strand und Felszähnen steht sie, im tiefen Meer schwimmt sie.
- Geröllhänge: Zwei Hänge mit der Steuerung hinaufgelaufen – die Figur kommt ein Stück hinauf und bleibt dann hängen (ohne Springen). Im Plan sind 49 % der Geröllfläche flacher als 42 Grad. Als sichere Abkürzung taugen sie also nicht.
- Browser/Handy, Umgebung allein: 56.300 bis 59.100 Dreiecke im Bild, 72 bis 83 Zeichenaufrufe (Budget 60.000 und 120) – eingehalten mit 900 Dreiecken Luft im dichtesten Blick. PC: 1,5 bis 2,7 Mio. Dreiecke, 140 bis 169 Aufrufe.
- Prüfläufe ohne Fehlschlag: `compile_check`, `phase1_check`, `phase3a_check`, `phase3b_check`, `phase3c_check`, `phase3e_check`, `m0_check`.
- Web-Build 20261225152500 lokal im Browser geladen: `/grafik/` (mit vier Angriffen und einem Lauf über den Weg) und Welt 1 ohne Konsolenfehler.
- Nicht geprüft: Bildrate, ein echtes Handy, ob das Gelände jetzt so wild wirkt, wie er es meint (das kann nur er sagen); Kamera in den neuen Mulden und an den Felszähnen (kein Film dieser Fassung).

**Gemessen (25.12.2026, dritte bis fünfte Fassung)**
- Lauftests ohne Hänger (wiederholt mit den festen Hindernissen): Hauptweg 99 m in 13,6 s bis auf die Turmspitze, dabei alle 22 Sammelräder am Weg eingesammelt; gegen das Boot gelaufen: die Figur kommt nicht mehr hindurch; abgesetzt auf Baumkrone, Dach des Leuchtturms und im Teich: die Figur steht dort bzw. watet; Wendeltreppe bis auf die Plattform des Baumhauses; vom Hügel über alle drei Brücken bis zur Schatzkiste. Steg und Felssockel des Leuchtturms tragen die Figur, Schwimmen im tiefen Wasser geht.
- Browser/Handy (Kompatibilität), Umgebung allein: 49.400 bis 57.300 Dreiecke im Bild, 54 bis 83 Zeichenaufrufe – das Budget aus `CLAUDE.md` (60.000 Dreiecke, 120 Aufrufe) ist für die Umgebung eingehalten, aber ausgeschöpft (dritte Fassung: 42.600 bis 51.100). Mit Figur 142.500 Dreiecke und 103 Aufrufe: Die Figur allein braucht dort rund 85.000, obwohl ihr Fell schon auf 3 Schichten steht. Auf seinem Handy läuft es trotzdem sehr flüssig (seine Angabe zur dritten Fassung).
- PC (Forward+): 2,0 bis 2,4 Mio. Dreiecke im Bild ohne Figur, 98 bis 163 Zeichenaufrufe; mit Figur 7,1 Mio. (das Fell) und 319 Aufrufe. Bildrate nicht gemessen: hier gibt es keine Grafikkarte.
- Licht der vereinfachten Fassung: Ohne Schatten der Sonne rechnet der Kompatibilitäts-Renderer das Licht in einem Durchgang und zeigt es dunkler als mit Schatten. `LevelLook` hat deshalb zwei Wertepaare: ohne Schatten Sonne 1,25 und Umgebungslicht 0,80 (nah an den PC-Werten 1,35 und 0,85), mit Schatten 0,68 und 0,40. Handys liefen vorher ohne Schatten mit den dunklen Werten – das ist damit behoben, aber nicht auf einem Handy angesehen.
- Bewegung: Zwei Bilder desselben Blicks zu verschiedenen Zeiten unterscheiden sich bei Mühlenflügeln, Gras und Meer; die Bewegung läuft also. Wie sie aussieht, ist nur im Film des Laufs zu sehen.
- Kamera: Film des Laufs über den ganzen Weg im Browser-Renderer angesehen – die Figur bleibt überall im Bild, die Kamera bleibt außerhalb der Turmwand. Am Wendelpfad ragen an zwei Stellen nahe Dinge groß ins Bild (das große Turmrad, die Haube der Mühle).
- Web-Paket: `index.pck` 57 MB (vor der Grafikprobe 44 MB). Web-Build 20261225095248 lokal im Browser geladen: `/grafik/` und Welt 1 ohne Konsolenfehler.

**Als Nächstes**
1. Seine Rückmeldung zur Grafikprobe abwarten: Trifft sie Vorlage A? Gibt er den Look frei?
2. Sparsame Figur für Browser und Handy (siehe „Offen“), damit auch mit Figur das Budget hält.
3. Erst nach seiner Freigabe Welt 1 umstellen, über die Generatoren. An `klapperklippen.tscn` und `kurbelhain.tscn` wird vorher nichts geändert.

**Offen an der Grafikprobe**
- Figur in der Browser-Fassung: rund 85.000 Dreiecke, damit liegt das Bild mit Figur über dem Budget. Nötig ist ein eigenes sparsames Figurenmodell aus der Figuren-Pipeline (`tools/blender/helden/`); einfaches Ausdünnen geht nicht, weil Mund, Schnabel und Lider als Formen im Netz stecken.
- Browser-Fassung ohne Schatten der Sonne: Palmen, Requisiten und Figur werfen dort keinen Schatten (die Figur hat ihren Fleck am Boden), das Gelände trägt gemalte Schatten.
- Die Schatzkiste ist Schmuck (lässt sich nicht öffnen). Mühle, Leuchtturm und Baumhaus haben keine Innenräume. Die Sammelräder zählen als Schrauben; ein eigenes Zeichen im HUD haben sie nicht.
- Budget der Browser-Fassung: seit der siebten Fassung 120.000 Dreiecke für die Umgebung, davon bis 104.300 genutzt. Die Figur braucht dort weiter rund 87.000 zusätzlich.
- Die Säulen, alten Zahnräder und das Treibholz stehen an festen Stellen und weichen den zufällig verteilten Kuppen nicht aus; sie stehen dann auf der Kuppe oder halb im Fels.
- Ob sich die Steuerung jetzt modern anfühlt, kann nur er am Gerät sagen: geprüft sind Regeln und Tests, nicht das Gefühl. Die Handy-Bedienung (Stick, Kamera per Wischen) wurde in dieser Runde nicht angefasst.
- Durchlaufen und Durchfallen: Er hat keine Stellen genannt; geschlossen ist, was fest aussieht. Bewuchs bleibt durchlässig. In der Browser-Fassung ist das sichtbare Gelände stark ausgedünnt, die Lauffläche aber genau – dort können Füße sichtbar einsinken oder schweben.
- Film des Laufs stammt aus der dritten Fassung; das Platschen ist in der fünften gefilmt, Staub beim Landen war im Film kaum zu erkennen.
- Fels: Steine wirken weiter wie gemauert – auf den neuen Geröllhängen fällt das stärker auf.
- Geröllhänge sind nur teilweise begehbar (siehe „Gemessen“). Sollen sie Abkürzungen sein, müssen sie flacher werden (`SCREE` in `probe_plan.py`) oder Stufen bekommen.
- Die Wegpunkte der Lauftests hängen am Gelände: nach jeder Änderung mit `python3 tools/tests/grafik_routen.py` neu erzeugen (Hauptweg, Wendeltreppe, Brücken; Aufruf steht im Skript).
- Nicht geprüft: Bildrate auf PC und Handy; die Fassung auf einem echten Handy; Ton; Kamera auf der Wendeltreppe und auf den Brücken (dort nur der Lauftest, kein Film).
- Ob sich beim Umstellen von Welt 1 die Form des Geländes ändern darf (rundere Klippen bei gleichen Wegen) oder nur Oberflächen, Bewuchs und Licht.
