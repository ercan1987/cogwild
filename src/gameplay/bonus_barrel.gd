class_name BonusBarrel
extends Triggerable
## Bonus-Fass: anhauen startet das Minispiel "12 Rädchen in 30 Sekunden". Die Rädchen erscheinen an den
## Markern unter "Spots" (oder im Kreis). Alle geschafft = Belohnung (reward_target.trigger()).

@export var hit_radius: float = 1.0
@export var time_limit: float = 30.0
@export var cog_count: int = 12
@export var ring_radius: float = 9.0
@export var reward_target: NodePath
@export var cog_scene: PackedScene = preload("res://scenes/gameplay/collectibles/cog.tscn")

var _running: bool = false
var _left_t: float = 0.0
var _cogs: Array[Node3D] = []
var _got: int = 0


func _ready() -> void:
	add_to_group(&"hittable")
	EventBus.collectible_picked.connect(_on_picked)


func hit_position() -> Vector3:
	return global_position + Vector3.UP * 0.8


func on_hit(_by: Node) -> void:
	if not _running and not is_completed:
		_start()


func _start() -> void:
	_running = true
	_got = 0
	_left_t = time_limit
	var spots: Node = get_node_or_null(^"Spots")
	for i in cog_count:
		var cog: Node3D = cog_scene.instantiate() as Node3D
		add_child(cog)
		if spots and i < spots.get_child_count():
			cog.global_position = (spots.get_child(i) as Node3D).global_position
		else:
			var a: float = TAU * i / cog_count
			cog.position = Vector3(cos(a) * ring_radius, 1.0 + (i % 3) * 1.2, sin(a) * ring_radius)
		_cogs.append(cog)
	EventBus.hud_message.emit("bonus_start")


func _process(delta: float) -> void:
	if not _running:
		return
	_left_t -= delta
	EventBus.minigame_timer.emit(maxf(0.0, _left_t), true)
	if _left_t <= 0.0:
		_stop()
		EventBus.hud_message.emit("bonus_fail")


func _on_picked(kind: StringName, _where: Vector3) -> void:
	if not _running or kind != &"cog":
		return
	_got += 1
	if _got >= cog_count:
		_stop()
		complete()
		var r: Node = get_node_or_null(reward_target)
		if r and r.has_method(&"trigger"):
			r.call(&"trigger")


func _stop() -> void:
	_running = false
	EventBus.minigame_timer.emit(0.0, false)
	for c: Node3D in _cogs:
		if is_instance_valid(c):
			c.queue_free()
	_cogs.clear()
