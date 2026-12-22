# Touch-Steuerung (Handy & Tablet)

Erscheint auf Handys/Tablets sofort, auf anderen Geräten bei der ersten Berührung. Quer halten (im Hochformat
erscheint ein Hinweis). Auf Touch-Geräten gibt es unten links einen Knopf „⛶ Vollbild“ (sperrt auf Android zusätzlich das Querformat).

| Geste | Wirkung |
|---|---|
| Linker Daumen irgendwo links | schwebender Analog-Stick: kleiner Ausschlag = schleichen, großer = rennen; rutscht der Daumen über den Rand, wandert der Stick mit |
| Wischen rechts | Kamera drehen (mit dezentem Auslaufen) |
| **Sprung** (groß) | springen; halten = flattern |
| **Hieb** | Krallenhieb, beim Rennen Rolle, in der Luft Picken |
| **Ducken** | in der Luft = Bohrer-Stampfer; vom Ducken-Knopf auf **Sprung** rutschen = Salto, auf **Hieb** = Ramm-Faust (ein Daumen reicht) |
| **F** | benutzen – leuchtet auf und zeigt die Aktion (z. B. „Pumpen“), sobald etwas in Reichweite ist |
| **?** | Pip um einen Tipp bitten |
| **Pip zurück** | erscheint nur, wenn Pip allein unterwegs ist |

Mehrere Finger gleichzeitig sind möglich (laufen + springen + Kamera). Kurze Vibration beim Drücken (Android).

## Technik

- `src/ui/touch/`: `TouchControls` (Anzeige), `TouchRouter` (welcher Finger gehört zu Stick, Kamera oder Knopf),
  `TouchStick`, `TouchCamera`, `TouchButton`, `TouchInput` (schickt echte `InputEventAction`s – das Spiel merkt keinen Unterschied zum Gamepad).
- Alle Werte in `resources/touch_config.tres` (`TouchConfig`): Stick-Radius, Totbereich, Kennlinie, Kamera-Empfindlichkeit, Nachgleiten, Knopfgrößen.
- Projekt: keine Maus-Emulation aus Berührungen (sonst würde jeder Tipp als Klick/Hieb zählen); **Physik-Interpolation an** –
  Bewegung und Kamera laufen damit auch auf 90/120-Hz-Displays flüssig.
- Web-Seite (`tools/web/head_include.html`): Browser-Gesten aus (kein Zoomen, Scrollen, Kontextmenü), Vollbild-Knopf.
- Test: `godot --headless --path . res://tools/tests/touch_check.tscn` (simulierte Finger, 11 Prüfungen).
