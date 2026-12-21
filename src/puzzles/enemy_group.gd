class_name EnemyGroup
extends Triggerable
## Gegnergruppe (z. B. Käferplage): meldet completed, wenn alle Gegner unter diesem Knoten besiegt sind.

var _left: int = 0


func _ready() -> void:
	for c: Node in get_children():
		if c is EnemyBase:
			_left += 1
			(c as EnemyBase).defeated.connect(_on_defeated)


func remaining() -> int:
	return _left


func _on_defeated(_e: EnemyBase) -> void:
	_left -= 1
	if _left <= 0:
		complete()
