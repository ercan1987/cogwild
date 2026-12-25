extends Node
## Rundgang durch die Sonderbewegungen des Duos im Level, mit fest eingespielten Eingaben. Gedacht für den Filmexport von Godot:
## godot --path . --write-movie <datei.avi> --fixed-fps 30 --resolution 960x540 res://tools/tests/duo_moves.tscn -- [Abschnitt ...]
## Abschnitte (ohne Angabe alle): wasser klettern wand seilbahn treffer tragen reden langeweile angriffe rutsche kanone.
## Protokolliert alle 0,2 s Abschnitt, Zustand und laufende Animation – daran lässt sich ohne Hinsehen prüfen, ob das Richtige spielt.

const TICKS: int = 60
const ALL: PackedStringArray = ["wasser", "klettern", "wand", "seilbahn", "treffer", "tragen", "reden", "langeweile", "angriffe", "rutsche", "kanone"]
const TITLES: Dictionary[String, String] = {
	"wasser": "Schwimmen · Wasser treten · Tauchen · Schweben · Torpedo", "klettern": "Klettern am Stamm · Festhalten", "wand": "Klettern an der Rankenwand",
	"seilbahn": "Seilbahn", "treffer": "Treffer · Niederlage · Aufrappeln", "tragen": "Tragen: stehen · gehen · laufen", "reden": "Reden: erst Marlo, dann Odette",
	"langeweile": "Langeweile: Strecken · Kratzen", "angriffe": "Ramm-Faust · Rolle · Picken", "rutsche": "Rutschen", "kanone": "Flug aus der Kanone",
}

var player: Player
var rig: CameraRig
var cam: Camera3D
var _label: String = ""
var _view: Vector3 = Vector3(1.6, 1.9, 4.6)   # Kamera von der Figur aus: rechts, hoch, hinter ihr
var _view_yaw: float = 0.0
var _aim: float = 0.9
var _log_in: float = 0.0
var _frames: int = 0   # Bilder seit dem Start: bei --fixed-fps 30 die Stelle im Film
var _title: Label


func _ready() -> void:
	var level: Node = (load("res://scenes/levels/trainingsplatz.tscn") as PackedScene).instantiate()
	add_child(level)
	if level.has_node(^"DebugOverlay"):
		level.get_node(^"DebugOverlay").set(&"visible", false)
	await _wait(0.2)
	player = get_tree().get_first_node_in_group(&"player") as Player
	rig = level.find_children("*", "CameraRig", true, false).front() as CameraRig
	cam = Camera3D.new()
	cam.fov = 50.0
	add_child(cam)
	var layer: CanvasLayer = CanvasLayer.new()
	layer.layer = 50
	add_child(layer)
	_title = Label.new()
	_title.position = Vector2(28, 84)
	_title.add_theme_font_size_override(&"font_size", 34)
	_title.add_theme_color_override(&"font_outline_color", Color(0.08, 0.06, 0.1))
	_title.add_theme_constant_override(&"outline_size", 10)
	layer.add_child(_title)
	var wanted: PackedStringArray = OS.get_cmdline_user_args()
	for part: String in (ALL if wanted.is_empty() else wanted):
		_label = part
		_title.text = TITLES.get(part, part)
		await call("_" + part)
		_release_all()
		await _wait(0.3)
	get_tree().quit()


func _process(delta: float) -> void:
	if player == null or cam == null:
		return
	cam.global_position = player.global_position + _view.rotated(Vector3.UP, _view_yaw)
	cam.look_at(player.global_position + Vector3.UP * _aim)
	cam.make_current()
	_frames += 1
	_log_in -= delta
	if _log_in <= 0.0:
		_log_in = 0.2
		print("%5.1f s | %s | %s | %s" % [float(_frames) / 30.0, _label, player.state_machine.state_name(), player.anim.current()])


# ------------------------------------------------------------------ Helfer

func _wait(seconds: float) -> void:
	for i: int in maxi(int(round(seconds * TICKS)), 1):
		await get_tree().physics_frame


func _hold(action: StringName, seconds: float, strength: float = 1.0) -> void:
	Input.action_press(action, strength)
	await _wait(seconds)
	Input.action_release(action)


func _release_all() -> void:
	for a: StringName in [&"move_forward", &"move_back", &"move_left", &"move_right", &"jump", &"crouch", &"attack", &"interact"]:
		Input.action_release(a)


## Figur hinstellen: Ort, Blickrichtung (auch die der Steuerung) und Kamerablick (rechts, hoch, hinter ihr; Zielhöhe).
func _put(at: Vector3, yaw: float, view: Vector3 = Vector3(1.6, 1.9, 4.6), aim: float = 0.9) -> void:
	player.set_locked(&"test", false)
	player.global_position = at
	player.velocity = Vector3.ZERO
	player.facing = yaw
	player.reset_physics_interpolation()
	player.state_machine.transition_to(&"Air" if not player.is_on_floor() else &"Idle")
	rig.yaw = yaw
	rig.yaw_goal = yaw
	_view = view
	_view_yaw = yaw
	_aim = aim
	await _wait(0.1)


func _yaw_to(dir: Vector3) -> float:
	return atan2(-dir.x, -dir.z)


func _first(type_name: String, index: int = 0) -> Node3D:
	return get_child(0).find_children("*", type_name, true, false)[index] as Node3D


# ------------------------------------------------------------------ Abschnitte

func _wasser() -> void:
	var water: WaterVolume = get_tree().get_first_node_in_group(&"water") as WaterVolume
	await _put(Vector3(water.global_position.x, water.surface_y() + 0.6, water.global_position.z + 2.0), 0.0, Vector3(2.4, 2.3, 3.0), 0.5)
	await _wait(2.2)                                   # treibt: SwimIdle
	await _hold(&"move_forward", 1.4)                  # schwimmt
	await _wait(1.2)
	Input.action_press(&"crouch"); await _wait(0.1); Input.action_release(&"crouch")   # abtauchen
	await _hold(&"crouch", 0.5)
	await _wait(1.6)                                   # schwebt: DiveIdle
	await _hold(&"move_back", 1.0)                     # taucht
	Input.action_press(&"attack"); await _wait(0.6); Input.action_release(&"attack")   # Torpedo
	await _wait(0.8)


func _klettern() -> void:
	var pole: Climbable = _first("Climbable") as Climbable
	await _put(pole.global_position + Vector3(0, 0.1, 1.6), 0.0, Vector3(3.0, 1.2, 1.2), 1.0)
	await _hold(&"move_forward", 1.1)                  # hin und hoch
	await _wait(2.0)                                   # hält sich fest: ClimbIdle
	await _hold(&"move_left", 0.8)                     # um den Stamm
	await _hold(&"move_forward", 0.7)
	await _wait(0.6)
	await _hold(&"jump", 0.1)
	await _wait(1.0)


func _wand() -> void:
	var wall: Climbable = null
	for n: Node in get_child(0).find_children("*", "Climbable", true, false):
		if (n as Climbable).mode == Climbable.Mode.WALL:
			wall = n as Climbable
	if wall == null:
		return
	var yaw: float = _yaw_to(wall.global_basis.z)
	await _put(wall.to_global(Vector3(0, 0.1, -2.0)), yaw, Vector3(2.6, 1.4, 3.4), 1.2)
	await _hold(&"move_forward", 2.4)
	await _wait(1.2)
	await _hold(&"move_right", 0.9)
	await _hold(&"jump", 0.1)
	await _wait(1.0)


func _seilbahn() -> void:
	var line: Zipline = _first("Zipline") as Zipline
	var dir: Vector3 = (line.end_global() - line.start_global()).normalized()
	await _put(line.start_global() - Vector3.UP * 1.3 + dir * 0.6, _yaw_to(dir), Vector3(2.4, 0.8, 2.0), 1.3)
	await _wait(2.6)


func _kanone() -> void:
	var cannon: BarrelCannon = _first("BarrelCannon") as BarrelCannon
	await _put(cannon.global_position + Vector3(0, 0.6, 0), 0.0, Vector3(2.2, 1.2, 3.6), 1.0)
	await _wait(0.8)
	await _hold(&"jump", 0.1)
	await _wait(2.6)


func _treffer() -> void:
	await _put(Vector3(0, 0.1, 6), 0.0, Vector3(-2.2, 1.5, -4.0), 0.9)   # von vorn
	await _wait(0.6)
	player.damage.take_hit(1, player.global_position + Vector3(0, 0, -1))
	await _wait(2.4)
	GameState.health = 1                               # der letzte Treffer: Zusammenbruch, dann Aufrappeln am Rücksetzpunkt
	player.damage.take_hit(1, player.global_position + Vector3(0, 0, -1))
	await _wait(player.damage.collapse_time + 2.2)


func _tragen() -> void:
	await _put(Vector3(0, 0.1, 6), 0.0, Vector3(2.4, 1.9, 4.6), 1.2)
	var item: Node3D = (load("res://scenes/moorprobe/hemmung.tscn") as PackedScene).instantiate() as Node3D
	get_child(0).add_child(item)
	item.global_position = player.global_position + Vector3(0, 0, -1.2)
	await _wait(0.5)
	await _hold(&"interact", 0.1)                      # aufheben
	await _wait(2.8)                                   # CarryIdle mit Ausgleichsschritt
	await _hold(&"move_forward", 1.6, 0.42)            # gehen
	await _hold(&"move_forward", 1.6)                  # laufen
	Input.action_press(&"move_forward")
	await _hold(&"jump", 0.3)
	await _wait(0.8)
	Input.action_release(&"move_forward")
	await _wait(1.0)
	await _hold(&"interact", 0.1)                      # ablegen
	await _wait(0.8)
	item.queue_free()


func _reden() -> void:
	await _put(Vector3(0, 0.1, 6), 0.0, Vector3(-1.8, 1.5, -3.6), 1.1)   # von vorn
	EventBus.dialogue_requested.emit(PackedStringArray(["intro_2", "bruno_frei_2"]), self)
	await _wait(3.4)
	await _hold(&"interact", 0.1)
	await _wait(0.2)
	await _hold(&"interact", 0.1)
	_view = Vector3(1.4, 1.7, 3.4)                     # Odette redet: von hinten
	await _wait(3.4)
	await _hold(&"interact", 0.1)
	await _wait(0.2)
	await _hold(&"interact", 0.1)
	await _wait(0.8)


func _langeweile() -> void:
	await _put(Vector3(0, 0.1, 6), 0.0, Vector3(-1.8, 1.5, -3.8), 1.0)   # von vorn
	for clip: StringName in [&"IdleStretch", &"IdleScratch"]:
		player.anim.play_soft(clip)
		await _wait(3.9)


func _angriffe() -> void:
	GameState.unlock(&"ram_fist", false)
	await _put(Vector3(0, 0.1, 6), 0.0, Vector3(3.2, 1.5, 3.2), 0.9)
	Input.action_press(&"crouch"); await _wait(0.2)
	await _hold(&"attack", 0.1)                        # Ramm-Faust
	Input.action_release(&"crouch")
	await _wait(1.2)
	Input.action_press(&"move_forward"); await _wait(1.0)
	await _hold(&"attack", 0.1)                        # Rolle aus dem Lauf
	await _wait(0.9)
	await _hold(&"jump", 0.25)
	await _hold(&"attack", 0.1)                        # Picken in der Luft
	await _wait(1.0)
	Input.action_release(&"move_forward")
	await _wait(0.6)


func _rutsche() -> void:
	var zone: SlideZone = (load("res://scenes/gameplay/traversal/slide_zone.tscn") as PackedScene).instantiate() as SlideZone
	get_child(0).add_child(zone)
	zone.size = Vector3(6, 3, 14)
	zone.global_position = Vector3(0, 1.0, -2)
	await _put(Vector3(0, 0.1, 4), 0.0, Vector3(2.6, 1.6, 3.6), 0.8)
	await _hold(&"move_forward", 0.4)
	await _wait(1.6)
	zone.queue_free()
