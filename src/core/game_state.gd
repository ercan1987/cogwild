extends Node
## Spielstand der laufenden Sitzung (Autoload "GameState"): Zähler der aktuellen Welt und Gesundheit.
## Speichern/Laden folgt in Phase 4 – bis dahin lebt alles nur im Speicher.

const KINDS: Array[StringName] = [&"gear", &"screw", &"robot", &"oil_can", &"clock_key"]
const START_HEALTH: int = 5
const OIL_CANS_PER_SEGMENT: int = 2

var world_id: StringName = &""
var counts: Dictionary = {}
var totals: Dictionary = {}
var max_health: int = START_HEALTH
var health: int = START_HEALTH
var abilities: Dictionary = {}
## Rätselbuch: gefundene Hinweis-IDs; taken: eingesammelte Objekte in nachgeladenen Gebieten (Knotenpfad).
var journal: PackedStringArray = []
var taken: Dictionary = {}


func _ready() -> void:
	EventBus.collectible_picked.connect(func(kind: StringName, _where: Vector3) -> void: add(kind, 1))
	_reset_counts()


## Neue Welt betreten: Zähler auf 0, Gesamtzahlen aus der LevelInfo übernehmen.
func start_world(id: StringName, world_totals: Dictionary) -> void:
	world_id = id
	taken.clear()
	_reset_counts()
	for k: StringName in world_totals:
		totals[k] = int(world_totals[k])
	heal_full()
	for k: StringName in KINDS:
		EventBus.collectible_count_changed.emit(k, counts[k], totals[k])


func add(kind: StringName, amount: int) -> void:
	if kind == &"honey":  # Honigtopf füllt Lebensenergie auf, wird nicht gezählt
		heal(amount)
		return
	counts[kind] = int(counts.get(kind, 0)) + amount
	EventBus.collectible_count_changed.emit(kind, counts[kind], int(totals.get(kind, 0)))
	if kind == &"oil_can" and counts[kind] % OIL_CANS_PER_SEGMENT == 0:
		max_health += 1
		heal_full()


func count(kind: StringName) -> int:
	return int(counts.get(kind, 0))


func total(kind: StringName) -> int:
	return int(totals.get(kind, 0))


## Zieht Segmente ab; gibt true zurück, wenn keine mehr übrig sind.
func damage(amount: int) -> bool:
	health = maxi(0, health - amount)
	EventBus.health_changed.emit(health, max_health)
	return health == 0


func heal(amount: int) -> void:
	health = mini(max_health, health + amount)
	EventBus.health_changed.emit(health, max_health)


## announce = false schaltet still frei (z. B. in Test-Levels), ohne Einblendung.
func unlock(ability: StringName, announce: bool = true) -> void:
	if abilities.has(ability):
		return
	abilities[ability] = true
	if announce:
		EventBus.ability_unlocked.emit(ability)


func has_ability(ability: StringName) -> bool:
	return abilities.has(ability)


func heal_full() -> void:
	heal(max_health)


func _reset_counts() -> void:
	for k: StringName in KINDS:
		counts[k] = 0
		totals[k] = 0


func note_hint(id: String) -> void:
	if not journal.has(id):
		journal.append(id)


func mark_taken(key: String) -> void:
	taken[key] = true


func is_taken(key: String) -> bool:
	return taken.has(key)
