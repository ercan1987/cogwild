class_name Collectible
extends Area3D
## Einsammelbares Objekt (Schraube, Zahnrad, Öldose, Uhrwerk-Schlüssel): dreht sich, wippt und
## verschwindet mit einem "Plopp", wenn Rusty es berührt. Meldet sich über EventBus.collectible_picked.
## Zahnräder lösen zusätzlich den Jubel-Moment aus. Mit "start_hidden" erscheint das Objekt erst,
## wenn ein LogicCounter (oder ein anderes Rätsel) trigger() aufruft.

@export var kind: StringName = &"screw"
@export var celebrate: bool = false
## Spruch nach dem Zahnrad-Jubel (Dialog-IDs, z. B. von Pip oder der Baronin).
@export var quip_ids: PackedStringArray = []
## Kamera zeigt kurz, wo das Zahnrad erscheint, wenn es per trigger() auftaucht.
@export var showcase: float = 0.0
@export var start_hidden: bool = false
@export var spin_speed: float = 3.0
@export var bob_height: float = 0.12
@export var bob_speed: float = 2.5

@onready var _visual: Node3D = $Visual
@onready var _sparkle: CPUParticles3D = $Sparkle

var _t: float = 0.0
var _picked: bool = false


func _ready() -> void:
	if _streamed() and GameState.is_taken(str(get_path())):  # in einem nachgeladenen Gebiet schon eingesammelt
		queue_free()
		return
	add_to_group(&"collectible")
	_t = randf() * TAU
	body_entered.connect(_on_body_entered)
	if start_hidden:
		visible = false
		set_deferred(&"monitoring", false)


func _process(delta: float) -> void:
	if _picked or not visible:
		return
	_t += delta
	_visual.rotation.y += spin_speed * delta
	_visual.position.y = sin(_t * bob_speed) * bob_height


## Belohnung eines Rätsels: Objekt taucht mit einem Hüpfer auf.
func trigger() -> void:
	if visible:
		return
	visible = true
	monitoring = true
	_sparkle.restart()
	_visual.scale = Vector3.ZERO
	create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT) \
		.tween_property(_visual, "scale", Vector3.ONE, 0.5)
	if showcase > 0.0:
		EventBus.showcase_requested.emit(self, showcase)


func _on_body_entered(body: Node) -> void:
	if _picked or not visible or not (body.is_in_group("player") or body.is_in_group("pip_active")):
		return
	_picked = true
	GameState.mark_taken(str(get_path()))
	set_deferred(&"monitoring", false)
	EventBus.collectible_picked.emit(kind, global_position)
	if celebrate:
		EventBus.gear_celebration_started.emit(self)
	_sparkle.restart()
	var t: Tween = create_tween().set_parallel()
	t.tween_property(_visual, "position:y", 1.2, 0.3).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	t.tween_property(_visual, "scale", Vector3(1.6, 1.6, 1.6), 0.12)
	t.chain().tween_property(_visual, "scale", Vector3.ZERO, 0.15)
	t.chain().tween_interval(0.5)
	t.chain().tween_callback(queue_free)


## Liegt das Objekt in einem nachgeladenen Gebiet (RegionStreamer)? Nur dort muss es sich merken, dass es weg ist.
func _streamed() -> bool:
	var n: Node = get_parent()
	while n:
		if n.is_in_group(&"streamed_cell"):
			return true
		n = n.get_parent()
	return false
