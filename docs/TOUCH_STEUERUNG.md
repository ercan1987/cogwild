# Touch-Steuerung (Handy & Tablet)

Erscheint auf Handys/Tablets sofort (auch iPad), auf anderen Geräten bei der ersten Berührung. Quer halten.
Beim ersten Antippen geht das Spiel in den Vollbildmodus (Android). Auf dem iPhone: im Teilen-Menü „Zum Home-Bildschirm“ –
dann startet Cogwild wie eine App im Vollbild und quer.

| Geste | Wirkung |
|---|---|
| Linker Daumen irgendwo links | schwebender Analog-Stick (Ruheplatz als Schatten sichtbar): kleiner Ausschlag = schleichen, großer = rennen; rutscht der Daumen über den Rand, wandert der Stick mit |
| Wischen rechts | Kamera drehen (mit dezentem Auslaufen) |
| Doppelt tippen rechts | Kamera hinter Rusty |
| **Sprung** (groß) | springen; halten = flattern; **vom Knopf weiterwischen = Kamera drehen** (Sprung bleibt gehalten) |
| **Hieb** | Krallenhieb, beim Rennen Rolle, in der Luft Picken |
| **Ducken** | in der Luft = Bohrer-Stampfer; vom Ducken-Knopf auf **Sprung** rutschen = Salto, auf **Hieb** = Ramm-Faust (ein Daumen reicht) |
| **Nutzen** | benutzen – leuchtet auf und zeigt die Aktion (z. B. „Uhr vor“), sobald etwas in Reichweite ist |
| **Zielen** | Ego-Blick an/aus (Wischen zielt, Hieb spuckt eine Mutter) |
| Tippen irgendwo | im Dialog weiterblättern, Kamerafahrt/Einstiegsflug überspringen |
| **?** / **Optionen** (oben rechts) | Pip um einen Tipp bitten / Kamera-Tempo, Knopfgröße, Auto-Kamera, Linkshänder (gespeichert) |
| **Pip zurück** | erscheint nur, wenn Pip allein unterwegs ist |

Mehrere Finger gleichzeitig sind möglich (laufen + springen + Kamera). Kurze Vibration beim Drücken (Android).
Auf Touch-Geräten folgt die Kamera beim Laufen früher und schneller (Optionen: „Auto-Kamera“) und zeigt etwas mehr (Sichtfeld 66°).

## Leistung auf dem Handy

Handy-Browser rendern sonst mit voller Geräteauflösung (z. B. 2532 × 1170) – das kostet ein Vielfaches und macht jede Eingabe zäh.
Das Autoload `Device` (`src/core/device_profile.gd`) rendert die 3D-Welt auf Mobilgeräten mit etwa 720 Pixel Höhe (Oberfläche bleibt scharf),
schaltet MSAA ab, begrenzt auf 60 Bilder/s und passt die 3D-Auflösung laufend an die Bildrate an (40–90 %).
Adress-Zusätze: `?fps` zeigt Bildrate und 3D-Auflösung, `?hd` schaltet das Handy-Profil ab.

## Technik

- `src/ui/touch/`: `TouchControls` (Anzeige), `TouchRouter` (welcher Finger gehört zu Stick, Kamera oder Knopf; Tipp = weiter), `TouchSettings` (Optionen),
  `TouchStick`, `TouchCamera`, `TouchButton`, `TouchInput` (schickt echte `InputEventAction`s – das Spiel merkt keinen Unterschied zum Gamepad).
- Alle Werte in `resources/touch_config.tres` (`TouchConfig`): Stick-Radius, Totbereich, Kennlinie, Kamera-Empfindlichkeit, Nachgleiten, Knopfgrößen.
- Projekt: keine Maus-Emulation aus Berührungen (sonst würde jeder Tipp als Klick/Hieb zählen); **Physik-Interpolation an** –
  Bewegung und Kamera laufen damit auch auf 90/120-Hz-Displays flüssig.
- Web-Seite (`tools/web/head_include.html`): Browser-Gesten aus (kein Zoomen, Scrollen, Kontextmenü), Vollbild beim ersten Tippen (kein Knopf mehr über dem Stick), Web-App-Manifest für „Zum Home-Bildschirm“.
- Test: `godot --headless --path . res://tools/tests/touch_check.tscn` (simulierte Finger, 17 Prüfungen).
