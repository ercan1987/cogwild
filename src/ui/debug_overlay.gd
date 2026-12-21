extends CanvasLayer
## Minimalistisches Debug-HUD: Zustand, Geschwindigkeit, FPS, gemessene Sprunghöhe.
## F3 blendet es ein/aus.

@onready var info: Label = $Panel/Info
@onready var help: Label = $Help

var _state: StringName = &"-"
var _last_jump: float = 0.0
var _best_jump: float = 0.0
var _zone: String = "-"


func _ready() -> void:
	EventBus.player_state_changed.connect(func(s: StringName) -> void: _state = s)
	EventBus.player_landed.connect(_on_landed)
	EventBus.camera_zone_entered.connect(func(z: Node) -> void: _zone = z.name)
	EventBus.camera_zone_exited.connect(func(_z: Node) -> void: _zone = "-")


func _on_landed(h: float) -> void:
	_last_jump = h
	_best_jump = maxf(_best_jump, h)


func _process(_delta: float) -> void:
	var p: Player = get_tree().get_first_node_in_group("player") as Player
	if p == null:
		return
	var hv: float = p.motor.horizontal_velocity().length()
	var air: float = maxf(0.0, p.global_position.y - p.takeoff_y) if not p.is_on_floor() else 0.0
	info.text = "Zustand: %s\nTempo: %.2f m/s   Vertikal: %.2f m/s\nLetzter Sprung: %.2f m   Rekord: %.2f m\nAktuelle Höhe: %.2f m\nBoden: %s   Kamerazone: %s\nFPS: %d" % [
		_state, hv, p.velocity.y, _last_jump, _best_jump, air, "ja" if p.is_on_floor() else "nein", _zone,
		Engine.get_frames_per_second()]


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"toggle_debug"):
		visible = not visible
