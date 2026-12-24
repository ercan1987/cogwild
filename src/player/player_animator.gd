class_name PlayerAnimator
extends Node
## Darstellung des Duos (Marlo mit Odette im Rucksack, scenes/characters/helden_spiel.tscn): spielt passend zum Zustand die Modell-Animationen,
## dreht die Figur in Blickrichtung und kümmert sich um Squash & Stretch sowie
## code-gesteuerte Körperdrehungen (Salto, Rolle, Stampfer).

const LOOPING: Array[StringName] = [&"Idle", &"Run", &"Fall", &"Flutter", &"Roll", &"Peck", &"Cheer", &"Swim", &"Dive", &"Climb", &"Slide", &"Hang"]
const STATE_ANIMS: Dictionary = {
	&"Idle": &"Idle", &"Move": &"Run", &"Flutter": &"Flutter", &"Salto": &"Salto",
	&"ClawAttack": &"Claw", &"Roll": &"Roll", &"AirPeck": &"Peck", &"GroundPound": &"Pound",
	&"Hurt": &"Hurt", &"Climb": &"Climb", &"Slide": &"Slide", &"Zipline": &"Hang", &"Swim": &"Swim", &"Dive": &"Dive", &"Torpedo": &"Dive", &"RamFist": &"Ram",
}

@export var blend_time: float = 0.08
@export var run_anim_speed: float = 5.0  ## Laufgeschwindigkeit (m/s), bei der "Run" mit 1.0x läuft
@export var squash_recover: float = 12.0

var player: Player
var _anim: AnimationPlayer
var _state: StringName = &"Idle"
var _squash: Vector3 = Vector3.ONE
var _override_t: float = 0.0
var _climb_speed: float = 0.0


func setup(p: Player) -> void:
	player = p
	_anim = p.body.find_children("*", "AnimationPlayer", true, false).front() as AnimationPlayer
	if _anim:
		for n: StringName in LOOPING:
			if _anim.has_animation(n):
				_anim.get_animation(n).loop_mode = Animation.LOOP_LINEAR
	EventBus.player_state_changed.connect(_on_state_changed)
	_play(&"Idle")


func _process(delta: float) -> void:
	if player == null:
		return
	_squash = _squash.lerp(Vector3.ONE, 1.0 - exp(-delta * squash_recover))
	player.visual.scale = _squash
	player.visual.rotation.y = player.facing
	_update_air_and_speed()


func squash(s: Vector3) -> void:
	_squash = s


## Drehung des Körpers (Salto, Rolle, Stampfer), unabhängig von der Blickrichtung.
func set_body_spin(pitch: float, yaw: float = 0.0) -> void:
	player.body.rotation = Vector3(pitch, yaw, 0.0)


## Kletter-Animation läuft nur, solange Rusty sich bewegt.
func set_climb_speed(v: float) -> void:
	_climb_speed = clampf(v, 0.0, 1.5)


## Spielt eine Sonder-Animation (z. B. "Cheer") für eine feste Zeit, Zustandswechsel warten solange.
func play_override(anim_name: StringName, duration: float) -> void:
	_override_t = duration
	_play(anim_name, 0.1)


func _on_state_changed(state_name: StringName) -> void:
	_state = state_name
	if _override_t > 0.0:
		return
	if STATE_ANIMS.has(state_name):
		_play(STATE_ANIMS[state_name])
	elif state_name == &"Air":
		_play(&"Jump" if player.velocity.y > 0.0 else &"Fall")


func _update_air_and_speed() -> void:
	if _anim == null:
		return
	if _override_t > 0.0:
		_override_t -= get_process_delta_time()
		if _override_t <= 0.0:
			_on_state_changed(_state)  # Sonder-Animation vorbei: zurück zur Zustands-Animation
		return
	_anim.speed_scale = 1.0
	if _state == &"Climb":
		_anim.speed_scale = _climb_speed
	elif _state == &"Move":
		var v: float = player.motor.horizontal_velocity().length()
		_anim.speed_scale = clampf(v / run_anim_speed, 0.4, 1.8)
	elif _state == &"Air" and player.velocity.y < -1.0 and _anim.current_animation == &"Jump":
		_play(&"Fall", 0.2)


func _play(anim_name: StringName, blend: float = -1.0) -> void:
	if _anim and _anim.has_animation(anim_name):
		_anim.play(anim_name, blend if blend >= 0.0 else blend_time)
