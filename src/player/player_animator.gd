class_name PlayerAnimator
extends Node
## Darstellung des Duos (Marlo mit Odette im Rucksack, scenes/characters/helden_spiel.tscn): spielt passend zum Zustand die
## Modell-Animationen, dreht die Figur in Blickrichtung und kümmert sich um Squash & Stretch sowie code-gesteuerte Körperdrehungen
## (Salto, Rolle, Stampfer). Am Boden wählt sie je nach Tempo und Ducken zwischen Stehen, Ducken, Schleichen, Gehen und Laufen.

const LOOPING: Array[StringName] = [&"Idle", &"Crouch", &"Sneak", &"Walk", &"Run", &"Fall", &"Flutter", &"Roll", &"Peck", &"Cheer", &"Swim", &"Dive", &"Climb", &"Slide", &"Hang"]
const STATE_ANIMS: Dictionary[StringName, StringName] = {
	&"Flutter": &"Flutter", &"Salto": &"Salto", &"ClawAttack": &"Claw", &"Roll": &"Roll", &"AirPeck": &"Peck", &"GroundPound": &"Pound", &"Hurt": &"Hurt",
	&"Climb": &"Climb", &"Slide": &"Slide", &"Zipline": &"Hang", &"Swim": &"Swim", &"Dive": &"Dive", &"Torpedo": &"Dive", &"RamFist": &"Ram",
}
const GROUND: Array[StringName] = [&"Idle", &"Move"]

@export var blend_time: float = 0.08
@export var ground_blend: float = 0.16       ## Überblenden zwischen Stehen, Gehen und Laufen
@export var walk_anim_speed: float = 2.6     ## Tempo (m/s), bei dem "Walk" mit 1.0x läuft
@export var run_anim_speed: float = 7.0      ## Tempo (m/s), bei dem "Run" mit 1.0x läuft
@export var sneak_anim_speed: float = 2.2
@export var run_above: float = 4.8           ## ab diesem Tempo wird aus Gehen Laufen ...
@export var walk_below: float = 4.0          ## ... und erst darunter wieder Gehen
@export var land_min_fall: float = 0.6       ## ab dieser Fallhöhe (m) federt die Landung sichtbar ein
@export var squash_recover: float = 12.0

var player: Player
var _anim: AnimationPlayer
var _state: StringName = &"Idle"
var _squash: Vector3 = Vector3.ONE
var _override_t: float = 0.0
var _climb_speed: float = 0.0
var _landing_t: float = 0.0    # so lange läuft noch die Lande-Animation


func setup(p: Player) -> void:
	player = p
	_anim = p.body.find_children("*", "AnimationPlayer", true, false).front() as AnimationPlayer
	if _anim:
		for n: StringName in LOOPING:
			if _anim.has_animation(n):
				_anim.get_animation(n).loop_mode = Animation.LOOP_LINEAR
	EventBus.player_state_changed.connect(_on_state_changed)
	EventBus.player_landed.connect(_on_landed)
	_play(&"Idle")
	if _anim:
		_anim.advance(0.0)   # sofort in die Grundhaltung: sonst steht die Figur ein Bild lang mit ausgebreiteten Armen da


func _process(delta: float) -> void:
	if player == null:
		return
	_squash = _squash.lerp(Vector3.ONE, 1.0 - exp(-delta * squash_recover))
	player.visual.scale = _squash
	player.visual.rotation.y = player.facing
	_landing_t = maxf(_landing_t - delta, 0.0)
	_update_air_and_speed(delta)


func squash(s: Vector3) -> void:
	_squash = s


## Drehung des Körpers (Salto, Rolle, Stampfer), unabhängig von der Blickrichtung.
func set_body_spin(pitch: float, yaw: float = 0.0) -> void:
	player.body.rotation = Vector3(pitch, yaw, 0.0)


## Kletter-Animation läuft nur, solange die Figur sich bewegt.
func set_climb_speed(v: float) -> void:
	_climb_speed = clampf(v, 0.0, 1.5)


## Spielt eine Sonder-Animation (z. B. "Cheer") für eine feste Zeit, Zustandswechsel warten solange.
func play_override(anim_name: StringName, duration: float, blend: float = 0.1) -> void:
	_override_t = duration
	_play(anim_name, blend)


func _on_state_changed(state_name: StringName) -> void:
	_state = state_name
	if _override_t > 0.0:
		return
	if STATE_ANIMS.has(state_name):
		_play(STATE_ANIMS[state_name])
	elif state_name == &"Air":
		_play(&"Jump" if player.velocity.y > 0.0 else &"Fall", blend_time if player.velocity.y > 0.0 else 0.2)
	elif state_name in GROUND and _landing_t <= 0.0:
		_play(_ground_anim(), ground_blend)


func _on_landed(_jump_height: float) -> void:
	var fall: float = player.peak_y - player.global_position.y
	if _override_t <= 0.0 and fall >= land_min_fall and player.motor.horizontal_velocity().length() < walk_below:
		_landing_t = _anim.get_animation(&"Land").length if _anim and _anim.has_animation(&"Land") else 0.0
		_play(&"Land", 0.04)


## Passende Animation am Boden: Stehen/Ducken ohne Tempo, sonst Schleichen (geduckt), Gehen oder Laufen.
func _ground_anim() -> StringName:
	var ducked: bool = player.held(&"crouch")
	if _state == &"Idle":
		return &"Crouch" if ducked else &"Idle"
	if ducked:
		return &"Sneak"
	var limit: float = walk_below if _anim.current_animation == &"Run" else run_above
	return &"Run" if player.motor.horizontal_velocity().length() > limit else &"Walk"


func _update_air_and_speed(delta: float) -> void:
	if _anim == null:
		return
	if _override_t > 0.0:
		_override_t -= delta
		if _override_t <= 0.0:
			_on_state_changed(_state)  # Sonder-Animation vorbei: zurück zur Zustands-Animation
		return
	_anim.speed_scale = 1.0
	var v: float = player.motor.horizontal_velocity().length()
	if _state == &"Climb":
		_anim.speed_scale = _climb_speed
	elif _state in GROUND:
		if _landing_t > 0.0 and _state == &"Idle":
			return   # die Landung federt noch aus
		_landing_t = 0.0
		var want: StringName = _ground_anim()
		if _anim.current_animation != want:
			_play(want, ground_blend)
		match want:
			&"Run": _anim.speed_scale = clampf(v / run_anim_speed, 0.65, 1.3)
			&"Walk": _anim.speed_scale = clampf(v / walk_anim_speed, 0.5, 1.75)
			&"Sneak": _anim.speed_scale = clampf(v / sneak_anim_speed, 0.4, 1.4)
	elif _state == &"Air" and player.velocity.y < -1.0 and _anim.current_animation == &"Jump":
		_play(&"Fall", 0.2)


func _play(anim_name: StringName, blend: float = -1.0) -> void:
	if _anim and _anim.has_animation(anim_name):
		_anim.play(anim_name, blend if blend >= 0.0 else blend_time)
