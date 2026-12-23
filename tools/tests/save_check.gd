extends "res://tools/tests/play_base.gd"
## Speicherstand: Fortschritt in der Moorprobe machen, speichern, Level neu laden – alles muss wieder da sein,
## ohne dass Jingles, Kamerafahrten oder Meldungen erneut abgespielt werden.

const D: float = 3.0
const DIALS: Array[String] = ["DialR", "DialG", "DialB"]


func _ready() -> void:
	_run.call_deferred()


func _load() -> void:
	lv = (load("res://scenes/levels/moorprobe.tscn") as PackedScene).instantiate()
	add_child(lv)
	p = lv.get_node("Player"); rig = lv.get_node("CameraRig")
	await _wait(1.2)


func _run() -> void:
	SaveManager.enabled = true
	SaveManager.clear()
	await _load()
	print("==== Speicherstand ====")
	# Fortschritt: Uhr, Becken, Drehräder + Tresor, Abkürzung, Schraube, Hemmung getragen und abgelegt
	WorldClock.set_phase(WorldClock.ABEND)
	var basin: WaterBasin = N("Becken/BeckenC") as WaterBasin
	basin.set_full(false); await _wait(3.0)
	for i in 3:
		(N("Werkstatt/Tresor/Door/" + DIALS[i]) as CodeDial).load_state([4, 9, 2][i])
	(N("Werkstatt/Tresor") as Node).call(&"_check")
	await _unlock(); await _wait(4.0); await _unlock()
	(N("Stumpf/ErreichtF2") as Triggerable).complete()
	var screw: Node3D = N("Dorf").find_child("Schraube*", false, false) as Node3D
	var screw_key: String = str(screw.get_path())
	await _put(screw.global_position); await _wait(0.6)
	var screws: int = GameState.count(&"screw")
	var carry: Node3D = N("Werkstatt/Hemmung")
	var carry_to: Vector3 = Vector3(20.0, D + 0.1, 30.0)
	carry.global_position = carry_to
	await _put(Vector3(-4, D, 33)); await _wait(0.5)
	_ok("Vorher: Tresor offen, Zahnrad sichtbar", (N("Werkstatt/Tresor") as Triggerable).is_completed and N("Werkstatt/ZahnradTresor").visible)
	SaveManager.save_now()
	var pos: Vector3 = p.global_position
	# Neu starten
	lv.queue_free(); await _wait(0.3)
	GameState.taken.clear(); WorldClock.reset()
	var jingles: Array[int] = [0]
	EventBus.showcase_started.connect(func(_t: Node3D) -> void: jingles[0] += 1)
	await _load()
	_ok("Tageszeit Abend wieder da", WorldClock.phase == WorldClock.ABEND)
	_ok("Becken C bleibt leer", not (N("Becken/BeckenC") as WaterBasin).full)
	_ok("Drehräder stehen auf 4-9-2", (N("Werkstatt/Tresor/Door/DialR") as CodeDial).value == 4 and (N("Werkstatt/Tresor/Door/DialB") as CodeDial).value == 2)
	_ok("Tresor bleibt offen, Zahnrad wartet", (N("Werkstatt/Tresor") as Triggerable).is_completed and N("Werkstatt/ZahnradTresor").visible)
	_ok("Ranken-Abkürzung bleibt", N("Stumpf/RankenAbkuerzung").visible)
	_ok("Geholte Schraube bleibt weg, Zähler stimmt", get_node_or_null(NodePath(screw_key)) == null and GameState.count(&"screw") == screws, "%d/%d" % [GameState.count(&"screw"), screws])
	_ok("Hemmung liegt, wo sie abgelegt wurde", N("Werkstatt/Hemmung").global_position.distance_to(carry_to) < 0.6)
	_ok("Rusty steht wieder am Speicherort", p.global_position.distance_to(pos) < 1.0, str(p.global_position.snapped(Vector3.ONE * 0.1)))
	_ok("Keine Kamerafahrt beim Laden", jingles[0] == 0 and not p.input_locked)
	SaveManager.clear()
	SaveManager.enabled = false
	_report("Speicherstand")
	get_tree().quit(1 if fails > 0 else 0)
