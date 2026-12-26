extends Node
## Spielstand der laufenden Sitzung (Autoload "GameState"): Zähler der aktuellen Welt und Gesundheit.
## Speichern/Laden übernimmt SaveManager über snapshot()/apply_snapshot().

const KINDS: Array[StringName] = [&"gear", &"screw", &"wichtel", &"robot", &"oil_can", &"clock_key"]
const START_HEALTH: int = 5
const OIL_CANS_PER_SEGMENT: int = 2

var world_id: StringName = &""
var counts: Dictionary = {}
var totals: Dictionary = {}
var max_health: int = START_HEALTH
var health: int = START_HEALTH
var abilities: Dictionary = {}
## Fähigkeiten, die eine Probe-Seite schenkt (z. B. /flug/ den Flug): gelten in jedem Level dieser Sitzung, kommen aber nicht in den Speicherstand.
var gifts: PackedStringArray = []
## Rätselbuch: gefundene Hinweis-IDs; taken: eingesammelte Objekte in nachgeladenen Gebieten (Knotenpfad).
var journal: PackedStringArray = []
## true, während ein Speicherstand eingespielt wird (keine Jingles, Kamerafahrten, Meldungen).
var restoring: bool = false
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


## Für den Speicherstand: Zähler, Fähigkeiten, Rätselbuch, eingesammelte Objekte.
func snapshot() -> Dictionary:
	var earned: Array = abilities.keys().filter(func(a: Variant) -> bool: return not gifts.has(str(a)))
	return {"counts": counts.duplicate(), "abilities": earned, "journal": Array(journal), "taken": taken.keys()}


func apply_snapshot(d: Dictionary) -> void:
	for k: Variant in d.get("counts", {}):
		counts[StringName(str(k))] = int(d["counts"][k])
	for a: Variant in d.get("abilities", []):
		abilities[StringName(str(a))] = true
	journal = PackedStringArray(d.get("journal", []))
	for t: Variant in d.get("taken", []):
		taken[str(t)] = true
	max_health = START_HEALTH + count(&"oil_can") / OIL_CANS_PER_SEGMENT
	heal_full()
	for k: StringName in KINDS:
		EventBus.collectible_count_changed.emit(k, count(k), total(k))
