extends Node
## Globaler Ereignis-Kanal (Autoload "EventBus"). Nur Signale, keine Logik.

## Der Spieler hat den Zustand gewechselt (Name des State-Knotens).
signal player_state_changed(state_name: StringName)
## Landung: Höhe des letzten Sprungs über dem Absprungpunkt in Metern.
signal player_landed(jump_height: float)
## Der Bohrer-Stampfer schlägt ein (Ort der Figur, Neigung des Bodens dort).
@warning_ignore("unused_signal")
signal player_pounded(where: Vector3, normal: Vector3)
## Der Spieler betritt / verlässt eine Kamerazone.
signal camera_zone_entered(zone: Node)
signal camera_zone_exited(zone: Node)
## Kamera kurz wackeln lassen (Stärke in Metern).
signal camera_shake(strength: float)
## Ego-Blick an/aus.
signal first_person_toggled(active: bool)
## Ein Sammelobjekt wurde aufgehoben (z. B. &"screw"). Zählen & Speichern folgen in späteren Phasen.
signal collectible_picked(kind: StringName, where: Vector3)
## Ein Zähler hat sich geändert (z. B. &"screw", 12 von 100).
signal collectible_count_changed(kind: StringName, count: int, total: int)
## Ein Goldenes Zahnrad wurde gefunden – Jubel-Moment (Kamera, Animation, Eingabe kurz gesperrt).
signal gear_celebration_started(gear: Node3D)
signal gear_celebration_finished
## Lebensenergie (Segmente) hat sich geändert.
signal health_changed(current: int, maximum: int)
## Der Spieler wurde getroffen bzw. hat alle Segmente verloren.
signal player_hurt(amount: int)
signal player_defeated
## Dialog: Anfrage mit Text-IDs aus data/dialogues.csv; source bekommt das Ende gemeldet.
signal dialogue_requested(ids: PackedStringArray, source: Node)
signal dialogue_started(source: Node)
signal dialogue_finished(source: Node)
## HUD komplett einblenden (Taste Tab).
signal hud_show_all_requested
## Luftvorrat unter Wasser (0…1); shown = Anzeige sichtbar (Rusty taucht).
signal air_changed(ratio: float, shown: bool)
## Kamera ist unter / über der Wasseroberfläche.
signal camera_underwater(active: bool)
## Neue Fähigkeit freigeschaltet (z. B. &"ram_fist" von Bruno).
signal ability_unlocked(ability: StringName)
## Minispiel-Uhr (Bonus-Fass): verbleibende Sekunden; shown = Anzeige sichtbar.
signal minigame_timer(seconds_left: float, shown: bool)
## Kurze Einblendung mitten im Bild (Text-ID aus data/dialogues.csv).
signal hud_message(text_id: String)
## Boss-Lebensbalken: Name (Text-ID), verbleibende Treffer, Gesamt, sichtbar?
signal boss_health(name_id: String, left: int, total: int, shown: bool)
## Weltuhr: neue Tageszeit (WorldClock.MORGEN … NACHT).
signal world_time_changed(phase: int)
## Kamera folgt vorübergehend einem anderen Knoten (z. B. Pip allein); null = wieder Rusty.
signal camera_focus_changed(node: Node3D)
## Pip ist allein unterwegs (Röhren) bzw. wieder im Werkzeugkasten.
signal pip_solo_changed(active: bool)
## Touch-Kamera: Drehung in Grad (x = Gieren, y = Neigen), wie Mausbewegung.
signal camera_drag(delta_deg: Vector2)
## Eine Dialogzeile wird angezeigt (für das Stimmen-Brabbeln).
signal dialogue_line_shown(speaker: String)
## Kurzes Geräusch abspielen (Name aus assets/audio/sfx ohne Endung).
signal sfx_requested(sound_name: String)
## Ursache-Wirkung-Kamera: zeigt kurz, was sich gerade verändert hat.
signal showcase_requested(target: Node3D, seconds: float)
signal showcase_started(target: Node3D)
signal showcase_finished
## Fortschritt (Rätselschritt, Becken, Gegenstand …) – der Speicherstand merkt ihn sich.
signal progress_changed

## Kurzer Zuruf (meist Pip) am Bildschirmrand, ohne das Spiel anzuhalten – Tipps, Schubser, Kontext-Hilfe.
@warning_ignore("unused_signal")
signal callout_requested(text_id: String)

## Flug: Odette schlägt mit den Flügeln (burst = das Zupacken zu Beginn). Für Windstoß, Federn und Staub.
@warning_ignore("unused_signal")
signal flight_flap(where: Vector3, burst: bool)
