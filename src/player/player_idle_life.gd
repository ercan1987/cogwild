class_name PlayerIdleLife
extends Node
## Leben im Stand: Gesten, solange Marlo oder Odette im Gespräch reden (wer spricht, sagt EventBus.dialogue_line_shown; die Namen
## kennt DuoLook), und kleine Einlagen wie Strecken oder Kratzen, wenn die Figur lange unbewegt steht.

@export var gesture_time: float = 3.4                    ## so lange gestikuliert, wer eine Zeile begonnen hat (endet früher mit dem Gespräch)
@export var bored_after: Vector2 = Vector2(9.0, 15.0)    ## Sekunden Stehen bis zur nächsten Einlage (zufällig zwischen x und y)
@export var bored_anims: Array[StringName] = [&"IdleStretch", &"IdleScratch"]

@onready var player: Player = owner as Player

var _look: DuoLook
var _gesture_left: float = 0.0
var _bored_in: float = 0.0
var _next: int = 0


func _ready() -> void:
	EventBus.dialogue_line_shown.connect(_on_line_shown)
	EventBus.dialogue_finished.connect(func(_source: Node) -> void: _gesture_left = 0.0)
	_bored_in = randf_range(bored_after.x, bored_after.y)


func _on_line_shown(speaker: String) -> void:
	if _look == null:
		_look = player.body.find_children("*", "DuoLook", true, false).front() as DuoLook
	var who: int = -1
	if _look:
		who = 0 if speaker in _look.marlo_names else (1 if speaker in _look.odette_names else -1)
	player.anim.talker = who
	_gesture_left = gesture_time if who >= 0 else 0.0


func _process(delta: float) -> void:
	var anim: PlayerAnimator = player.anim
	_gesture_left = maxf(_gesture_left - delta, 0.0)
	if _gesture_left <= 0.0:
		anim.talker = -1
	if anim.current() != &"Idle" or player.input_locked:   # nur aus dem ruhigen Stehen heraus, nie im Gespräch
		_bored_in = randf_range(bored_after.x, bored_after.y)
		return
	_bored_in -= delta
	if _bored_in <= 0.0 and not bored_anims.is_empty():
		anim.play_soft(bored_anims[_next % bored_anims.size()])
		_next += 1
