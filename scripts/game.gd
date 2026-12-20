extends Node
## Spielstand, Eingaben, Definitionen. Autoload "Game".

signal changed(kind: String)

const SAVE_PATH := "user://cogwild_save.json"

const CHARS := {
	"rusty": {"name": "Rusty & Pip", "short": "Rusty", "color": Color(1.0, 0.8, 0.2), "screw": "gelb",
		"voice": "rusty", "desc": "Flattern, Salto-Sprung, Spring-Pads, gelbe Schrauben"},
	"bruno": {"name": "Bruno & Pip", "short": "Bruno", "color": Color(0.3, 0.6, 1.0), "screw": "blau",
		"voice": "bruno", "desc": "Fausthieb zertrümmert Felsen, Buddel-Pads, blaue Schrauben – Pip kann ihn nur kurz tragen"},
}

const WORLDS := {
	"hub": {"name": "Kurbelhain", "gears": 2, "screws": {"rusty": 20}, "robots": 0},
	"level1": {"name": "Klapperklippen", "gears": 10, "screws": {"rusty": 50, "bruno": 50}, "robots": 5},
}

const MOVES := {
	"flutter": ["Flattern", "Halte SPRINGEN in der Luft – Pip flattert und bremst den Fall. (Bruno ist ihm fast zu schwer …)"],
	"salto": ["Salto-Sprung", "Ducken (SHIFT) + SPRINGEN = riesiger Sprung nach oben."],
	"pound": ["Bohrer-Stampfer", "In der Luft DUCKEN (SHIFT) – Rusty kracht nach unten. Drückt Schalter!"],
	"shoot": ["Muttern-Spucker", "K / Rechtsklick – Pip spuckt Muttern. Braucht Muttern-Munition."],
	"dive": ["Tauchen", "Im Wasser DUCKEN zum Abtauchen, SPRINGEN zum Hochschwimmen."],
}

var state := {}
var main: Node = null  # wird von main.gd gesetzt
var current_world := "hub"
var hp := 5
var screw_streak := 0
var screw_streak_t := 0.0
var music_vol := 0.8
var sfx_vol := 1.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_setup_input()
	new_state()
	load_game()


func _process(delta: float) -> void:
	if screw_streak_t > 0.0:
		screw_streak_t -= delta
		if screw_streak_t <= 0.0:
			screw_streak = 0


func new_state() -> void:
	state = {
		"collected": {},
		"moves": {},
		"flags": {},
		"char": "rusty",
		"unlocked_chars": {"rusty": true},
		"max_hp": 5,
		"nuts": 0,
		"started": false,
	}
	hp = 5


# ------------------------------------------------------------------ Sammeln & Zählen

func has(id: String) -> bool:
	return state.collected.has(id)


func collect(id: String, kind: String) -> void:
	state.collected[id] = kind
	changed.emit(kind)


func flag(f: String) -> bool:
	return state.flags.get(f, false)


func set_flag(f: String, v := true) -> void:
	state.flags[f] = v
	changed.emit("flag")


func knows(move: String) -> bool:
	return state.moves.get(move, false)


func learn(move: String) -> void:
	state.moves[move] = true
	changed.emit("move")


func count(kind: String, world := "", char_id := "") -> int:
	var n := 0
	for id in state.collected:
		var k: String = state.collected[id]
		if k != kind:
			continue
		if world != "" and not id.begins_with(world + ":"):
			continue
		if char_id != "" and not id.contains(":" + char_id + ":"):
			continue
		n += 1
	return n


func gears() -> int:
	return count("gear")


func screws_total() -> int:
	return count("screw")


func cur_char() -> String:
	return state.char


func char_color(c := "") -> Color:
	return CHARS[c if c != "" else state.char].color


func add_nuts(n: int) -> void:
	state.nuts = clampi(state.nuts + n, 0, 99)
	changed.emit("nut")


func heal(n := 1) -> void:
	hp = mini(hp + n, state.max_hp)
	changed.emit("hp")


# ------------------------------------------------------------------ Speichern

func save_game() -> void:
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify({"state": state, "world": current_world, "music": music_vol, "sfx": sfx_vol}))


func load_game() -> bool:
	if not FileAccess.file_exists(SAVE_PATH):
		return false
	var f := FileAccess.open(SAVE_PATH, FileAccess.READ)
	if not f:
		return false
	var d = JSON.parse_string(f.get_as_text())
	if typeof(d) != TYPE_DICTIONARY or not d.has("state"):
		return false
	var s: Dictionary = d.state
	new_state()
	for k in s:
		state[k] = s[k]
	state.max_hp = int(state.max_hp)
	state.nuts = int(state.nuts)
	hp = state.max_hp
	current_world = d.get("world", "hub")
	music_vol = d.get("music", 0.8)
	sfx_vol = d.get("sfx", 1.0)
	return true


func has_save() -> bool:
	return FileAccess.file_exists(SAVE_PATH) and state.get("started", false)


func wipe() -> void:
	new_state()
	current_world = "hub"
	if FileAccess.file_exists(SAVE_PATH):
		DirAccess.remove_absolute(SAVE_PATH)


# ------------------------------------------------------------------ Eingabe

func _key(action: String, keys: Array, pad_buttons := [], axes := []) -> void:
	if not InputMap.has_action(action):
		InputMap.add_action(action, 0.25)
	for k in keys:
		var e := InputEventKey.new()
		e.physical_keycode = k
		InputMap.action_add_event(action, e)
	for b in pad_buttons:
		var j := InputEventJoypadButton.new()
		j.button_index = b
		InputMap.action_add_event(action, j)
	for a in axes:
		var m := InputEventJoypadMotion.new()
		m.axis = a[0]
		m.axis_value = a[1]
		InputMap.action_add_event(action, m)


func _setup_input() -> void:
	_key("left", [KEY_A, KEY_LEFT], [JOY_BUTTON_DPAD_LEFT], [[JOY_AXIS_LEFT_X, -1.0]])
	_key("right", [KEY_D, KEY_RIGHT], [JOY_BUTTON_DPAD_RIGHT], [[JOY_AXIS_LEFT_X, 1.0]])
	_key("up", [KEY_W, KEY_UP], [JOY_BUTTON_DPAD_UP], [[JOY_AXIS_LEFT_Y, -1.0]])
	_key("down", [KEY_S, KEY_DOWN], [JOY_BUTTON_DPAD_DOWN], [[JOY_AXIS_LEFT_Y, 1.0]])
	_key("jump", [KEY_SPACE], [JOY_BUTTON_A])
	_key("attack", [KEY_J], [JOY_BUTTON_X])
	var mb := InputEventMouseButton.new()
	mb.button_index = MOUSE_BUTTON_LEFT
	InputMap.action_add_event("attack", mb)
	_key("shoot", [KEY_K], [JOY_BUTTON_Y])
	var mb2 := InputEventMouseButton.new()
	mb2.button_index = MOUSE_BUTTON_RIGHT
	InputMap.action_add_event("shoot", mb2)
	_key("crouch", [KEY_SHIFT, KEY_C], [], [[JOY_AXIS_TRIGGER_LEFT, 1.0], [JOY_AXIS_TRIGGER_RIGHT, 1.0]])
	_key("interact", [KEY_F, KEY_ENTER], [JOY_BUTTON_B])
	_key("cam_left", [KEY_Q], [JOY_BUTTON_LEFT_SHOULDER], [[JOY_AXIS_RIGHT_X, -1.0]])
	_key("cam_right", [KEY_E], [JOY_BUTTON_RIGHT_SHOULDER], [[JOY_AXIS_RIGHT_X, 1.0]])
	_key("cam_up", [KEY_R], [], [[JOY_AXIS_RIGHT_Y, -1.0]])
	_key("cam_down", [KEY_V], [], [[JOY_AXIS_RIGHT_Y, 1.0]])
	_key("pause", [KEY_ESCAPE, KEY_P], [JOY_BUTTON_START])
	_key("confirm", [KEY_SPACE, KEY_ENTER, KEY_F, KEY_J], [JOY_BUTTON_A, JOY_BUTTON_B])
