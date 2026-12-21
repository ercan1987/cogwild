extends Node
## Globaler Ereignis-Kanal (Autoload "EventBus"). Nur Signale, keine Logik.

## Der Spieler hat den Zustand gewechselt (Name des State-Knotens).
signal player_state_changed(state_name: StringName)
## Landung: Höhe des letzten Sprungs über dem Absprungpunkt in Metern.
signal player_landed(jump_height: float)
## Der Spieler betritt / verlässt eine Kamerazone.
signal camera_zone_entered(zone: Node)
signal camera_zone_exited(zone: Node)
## Kamera kurz wackeln lassen (Stärke in Metern).
signal camera_shake(strength: float)
## Ego-Blick an/aus.
signal first_person_toggled(active: bool)
## Ein Sammelobjekt wurde aufgehoben (z. B. &"screw"). Zählen & Speichern folgen in späteren Phasen.
signal collectible_picked(kind: StringName, where: Vector3)
