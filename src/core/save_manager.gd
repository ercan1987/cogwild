extends Node
## Speicherstand (Autoload "SaveManager"): eine JSON-Datei in user:// (im Browser dauerhaft im Speicher
## der Seite). Pro Welt: Zähler, Fähigkeiten, Rätselbuch, eingesammelte Objekte, gelöste Rätselschritte
## (Triggerables), Zustände einzelner Objekte (save_state/load_state), Uhrzeit und Rustys Position.
## Gespeichert wird kurz nach jedem Fortschritt. "?neu" in der Adresse (oder --neu) beginnt neu.
## In Tests (headless) oder mit --nosave ist er aus.

const PATH: String = "user://cogwild_save.json"

var enabled: bool = true
var _data: Dictionary = {}
var _root: Node
var _dirty: float = -1.0
var _pos_t: float = 0.0


func _ready() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	enabled = DisplayServer.get_name() != "headless" and not "--nosave" in args
	var fresh: bool = "--neu" in args
	if OS.has_feature("web"):
		fresh = fresh or str(JavaScriptBridge.eval("location.search", true)).contains("neu")
	if fresh:
		DirAccess.remove_absolute(PATH)
	_read()
	EventBus.progress_changed.connect(mark_dirty)
	EventBus.collectible_picked.connect(func(_k: StringName, _w: Vector3) -> void: mark_dirty())
	EventBus.world_time_changed.connect(func(_p: int) -> void: mark_dirty())


func mark_dirty() -> void:
	if enabled and not GameState.restoring and _root:
		_dirty = 0.8


func _process(delta: float) -> void:
	if _dirty > 0.0:
		_dirty -= delta
		if _dirty <= 0.0:
			save_now()
	_pos_t += delta
	if _pos_t > 15.0:
		_pos_t = 0.0
		mark_dirty()


## Beim Start einer Welt (LevelInfo): gespeicherten Zustand einspielen – ohne Jingles, Kameras, Meldungen.
func restore(root: Node) -> void:
	_root = root
	var w: Dictionary = _data.get(str(GameState.world_id), {})
	if not enabled or w.is_empty():
		return
	GameState.restoring = true
	WorldClock.set_phase(int(w.get("phase", WorldClock.phase)))
	for path: Variant in w.get("done", []):
		var t: Triggerable = root.get_node_or_null(NodePath(str(path))) as Triggerable
		if t and not t.is_completed:
			t.complete()
	var states: Dictionary = w.get("states", {})
	for n: Node in _walk(root, []):
		var key: String = str(root.get_path_to(n))
		if states.has(key) and n.has_method(&"load_state"):
			n.call(&"load_state", states[key])
	GameState.apply_snapshot(w.get("game", {}))
	for key: String in GameState.taken:
		var c: Node = get_node_or_null(NodePath(key))
		if c:
			c.queue_free()
	var p: Player = root.get_tree().get_first_node_in_group(&"player") as Player
	var pos: Array = w.get("pos", [])
	if p and pos.size() == 3:
		p.global_position = Vector3(pos[0], pos[1], pos[2])
		p.reset_physics_interpolation()
	GameState.restoring = false
	EventBus.hud_message.emit("spielstand_geladen")


func save_now() -> void:
	if not enabled or _root == null or not is_instance_valid(_root):
		return
	var done: Array = []
	var states: Dictionary = {}
	for n: Node in _walk(_root, []):
		if n is Triggerable and (n as Triggerable).is_completed:
			done.append(str(_root.get_path_to(n)))
		if n.has_method(&"save_state"):
			states[str(_root.get_path_to(n))] = n.call(&"save_state")
	var w: Dictionary = {"phase": WorldClock.phase, "done": done, "states": states, "game": GameState.snapshot()}
	var p: Player = _root.get_tree().get_first_node_in_group(&"player") as Player
	if p and p.is_on_floor() and not p.input_locked and _root.get_tree().get_first_node_in_group(&"streamed_cell") == null:
		w["pos"] = [p.global_position.x, p.global_position.y + 0.2, p.global_position.z]
	elif _data.get(str(GameState.world_id), {}).has("pos"):
		w["pos"] = _data[str(GameState.world_id)]["pos"]
	_data[str(GameState.world_id)] = w
	var f: FileAccess = FileAccess.open(PATH, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(_data))


func has_save(world: StringName) -> bool:
	return _data.has(str(world))


func clear() -> void:
	_data.clear()
	DirAccess.remove_absolute(PATH)


func _read() -> void:
	if not FileAccess.file_exists(PATH):
		return
	var v: Variant = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	_data = v if v is Dictionary else {}


func _walk(n: Node, out: Array) -> Array:
	for c: Node in n.get_children():
		out.append(c)
		_walk(c, out)
	return out
