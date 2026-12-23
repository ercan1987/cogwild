class_name CrumblePlatform
extends AnimatableBody3D
## Bröckel-Plattform: Steht Rusty drauf, wackelt sie kurz und stürzt dann ab. Nach "respawn" Sekunden
## ist sie wieder da. Schnell weiterhüpfen!

@export var shake_time: float = 0.7
@export var respawn: float = 4.0

@onready var _detector: Area3D = $Detector
@onready var _model: Node3D = $Model

var _home: Vector3
var _state: int = 0  # 0 heil, 1 wackelt, 2 weg
var _t: float = 0.0


func _ready() -> void:
	_home = position
	_detector.collision_layer = 0
	_detector.collision_mask = 2


func _physics_process(delta: float) -> void:
	_t += delta
	match _state:
		0:
			if not _detector.monitoring:
				return
			for b: Node3D in _detector.get_overlapping_bodies():
				if b is Player and (b as Player).is_on_floor():
					_state = 1
					_t = 0.0
		1:
			_model.position = Vector3(sin(_t * 60.0) * 0.06, 0, cos(_t * 47.0) * 0.06)
			if _t >= shake_time:
				_state = 2
				_t = 0.0
				collision_layer = 0
				var tw: Tween = create_tween()
				tw.tween_property(_model, "position:y", -10.0, 0.9).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
				tw.parallel().tween_property(_model, "rotation:z", 0.8, 0.9)
		2:
			if _t >= respawn:
				_state = 0
				collision_layer = 1
				_model.position = Vector3.ZERO
				_model.rotation = Vector3.ZERO
				_model.scale = Vector3(0.2, 0.2, 0.2)
				create_tween().tween_property(_model, "scale", Vector3.ONE, 0.35).set_trans(Tween.TRANS_BACK)
