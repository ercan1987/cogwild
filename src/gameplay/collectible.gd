class_name Collectible
extends Area3D
## Einsammelbares Objekt (z. B. Schraube): dreht sich, wippt und verschwindet mit einem
## kleinen "Plopp"-Effekt, wenn Rusty es berührt. Meldet sich über EventBus.collectible_picked.
## Zählen und Speichern kommen in einer späteren Phase.

@export var kind: StringName = &"screw"
@export var spin_speed: float = 3.0
@export var bob_height: float = 0.12
@export var bob_speed: float = 2.5

@onready var _visual: Node3D = $Visual
@onready var _sparkle: CPUParticles3D = $Sparkle

var _t: float = 0.0
var _picked: bool = false


func _ready() -> void:
	_t = randf() * TAU
	body_entered.connect(_on_body_entered)


func _process(delta: float) -> void:
	if _picked:
		return
	_t += delta
	_visual.rotation.y += spin_speed * delta
	_visual.position.y = sin(_t * bob_speed) * bob_height


func _on_body_entered(body: Node) -> void:
	if _picked or not body.is_in_group("player"):
		return
	_picked = true
	set_deferred(&"monitoring", false)
	EventBus.collectible_picked.emit(kind, global_position)
	_sparkle.restart()
	var t: Tween = create_tween().set_parallel()
	t.tween_property(_visual, "position:y", 1.2, 0.3).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	t.tween_property(_visual, "scale", Vector3(1.6, 1.6, 1.6), 0.12)
	t.chain().tween_property(_visual, "scale", Vector3.ZERO, 0.15)
	t.chain().tween_interval(0.5)
	t.chain().tween_callback(queue_free)
