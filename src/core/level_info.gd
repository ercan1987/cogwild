class_name LevelInfo
extends Node
## Gehört in jede Welt-Szene: meldet Welt-ID und Gesamtzahlen an den GameState und
## prüft beim Start, ob die tatsächlich platzierten Sammelobjekte zu den Soll-Zahlen passen.

@export var world_id: StringName = &"trainingsplatz"
## Soll-Zahlen dieser Welt, z. B. {"gear": 10, "screw": 100}. Leer = automatisch zählen.
@export var totals: Dictionary = {}
## Zusätzlich zu den gezählten Objekten (z. B. Zahnräder, die erst als Belohnung erscheinen).
@export var extra: Dictionary = {}
## Nur für Test-Level: Fähigkeiten, die hier von Anfang an verfügbar sind (z. B. "ram_fist").
@export var test_abilities: PackedStringArray = []
## Musik der Welt (Datei in assets/audio/music ohne Endung).
@export var music: String = ""
## Flug: so weit von der Mitte der Welt und so hoch trägt Odette (0 = ohne Grenze). Dahinter drückt der Wind sanft zurück.
@export var flight_radius: float = 0.0
@export var flight_ceiling: float = 0.0


func _ready() -> void:
	add_to_group(&"level_info")
	_start.call_deferred()  # erst wenn alle ScrewPaths ihre Schrauben erzeugt haben


func _start() -> void:
	var found: Dictionary = count_placed()
	for k: Variant in extra:
		found[k] = int(found.get(k, 0)) + int(extra[k])
	var use: Dictionary = totals if not totals.is_empty() else found
	for k: Variant in totals:
		if int(found.get(k, 0)) != int(totals[k]):
			push_warning("%s: %s – platziert %d, Soll %d" % [world_id, k, int(found.get(k, 0)), int(totals[k])])
	GameState.start_world(world_id, use)
	WorldClock.reset()
	for a: String in test_abilities + GameState.gifts:
		GameState.unlock(StringName(a), false)
	Audio.start_world(music)
	SaveManager.restore(get_parent())
	if not GameState.gifts.is_empty():
		_announce_gifts()


## Geschenkte Fähigkeiten (Probe-Seiten wie /flug/) erst ansagen, wenn die Figur steuerbar ist – sonst verpufft der Hinweis im
## Einstiegsflug der Kamera.
func _announce_gifts() -> void:
	var player: Player = get_tree().get_first_node_in_group(&"player") as Player
	await get_tree().create_timer(1.0).timeout
	while is_instance_valid(player) and player.input_locked:
		await get_tree().create_timer(0.5).timeout
	for a: String in GameState.gifts:
		EventBus.hud_message.emit("ability_%s" % a)


func count_placed() -> Dictionary:
	var found: Dictionary = {}
	for n: Node in get_tree().get_nodes_in_group("collectible"):
		var kind: StringName = n.get(&"kind")
		found[kind] = int(found.get(kind, 0)) + 1
	for n: Node in get_tree().get_nodes_in_group("collectible_container"):  # Kisten mit Inhalt
		var kind: StringName = n.get(&"kind")
		found[kind] = int(found.get(kind, 0)) + int(n.get(&"amount"))
	return found
