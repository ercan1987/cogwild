class_name PlayerSteps
extends Node3D
## Schritte beim Laufen: Jedes Mal, wenn in der Lauf-Animation ein Fuß aufsetzt, stiebt dort eine kleine Staubwolke auf. Das bindet
## die Füße sichtbar an den Boden. Kinder: zwei einmalig feuernde Partikel-Knoten "Rechts" und "Links" an den Füßen.

## Zeitpunkte (s) je Animation, an denen der rechte (x) und der linke Fuß (y) aufsetzen (tools/blender/helden/clips_ground.py).
@export var footfalls: Dictionary[StringName, Vector2] = {&"Run": Vector2(0.0, 0.2), &"CarryRun": Vector2(0.0, 0.2)}
@export var min_speed: float = 4.0   ## nur wer wirklich läuft, wirbelt Staub auf

@onready var player: Player = owner as Player
@onready var _feet: Array[CPUParticles3D] = [$Rechts as CPUParticles3D, $Links as CPUParticles3D]

var _last_time: float = 0.0


func _process(_delta: float) -> void:
	var clip: StringName = player.anim.current()
	var now: float = player.anim.clip_time()
	var before: float = _last_time
	_last_time = now
	if not footfalls.has(clip) or not player.is_on_floor() or player.motor.horizontal_velocity().length() < min_speed:
		return
	var marks: Vector2 = footfalls[clip]
	for i: int in 2:
		if _passed(before, now, marks[i]):
			_feet[i].restart()


## Liegt mark zwischen zwei aufeinanderfolgenden Zeiten einer Schleife (auch über deren Ende hinweg)?
func _passed(before: float, now: float, mark: float) -> bool:
	if now >= before:
		return before < mark and mark <= now
	return mark > before or mark <= now
