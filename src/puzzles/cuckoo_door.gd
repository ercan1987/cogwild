class_name CuckooDoor
extends AnimatableBody3D
## Kuckuckstür: öffnet sich bei jedem Wechsel der Tageszeit für open_time Sekunden – aber nur,
## wenn das Uhrwerk läuft. Der Kuckuck (Kind "Bird") springt dabei heraus.

@export var mechanism: NodePath
@export var offset: Vector3 = Vector3(0, 2.4, 0)
@export var open_time: float = 6.0
@export var bird_out: Vector3 = Vector3(0, 0, 1.2)

var is_open: bool = false
var _home: Vector3
var _bird_home: Vector3


func _ready() -> void:
	_home = position
	var b: Node3D = get_node_or_null(^"../Bird") as Node3D
	if b:
		_bird_home = b.position
	EventBus.world_time_changed.connect(func(_p: int) -> void: _cuckoo())


func _cuckoo() -> void:
	var m: Mechanism = get_node_or_null(mechanism) as Mechanism
	if m == null or not m.running or is_open:
		return
	is_open = true
	var b: Node3D = get_node_or_null(^"../Bird") as Node3D
	var t: Tween = create_tween().set_trans(Tween.TRANS_BACK)
	t.tween_property(self, "position", _home + offset, 0.5)
	if b:
		t.parallel().tween_property(b, "position", _bird_home + bird_out, 0.4)
		t.tween_property(b, "position", _bird_home, 0.4).set_delay(1.0)
	t.tween_interval(open_time)
	t.tween_property(self, "position", _home, 0.6)
	t.tween_callback(func() -> void: is_open = false)
