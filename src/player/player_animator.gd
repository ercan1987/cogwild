class_name PlayerAnimator
extends Node
## Darstellung des Duos (Marlo mit Odette im Rucksack, scenes/characters/helden_spiel.tscn): spielt passend zur Lage die
## Modell-Animationen (welche, entscheidet AnimRules), dreht die Figur in Blickrichtung und kümmert sich um Squash & Stretch sowie
## code-gesteuerte Körperdrehungen (Salto, Rolle, Stampfer, Torpedo).

@export var blend_time: float = 0.08
@export var ground_blend: float = 0.16       ## Überblenden zwischen Stehen, Gehen und Laufen
@export var calm_blend: float = 0.3          ## Überblenden zwischen Bewegung und Ruhe-Fassung im Wasser, am Stamm und in der Luft
@export var walk_anim_speed: float = 2.6     ## Tempo (m/s), bei dem "Walk" mit 1.0x läuft
@export var run_anim_speed: float = 7.0      ## Tempo (m/s), bei dem "Run" mit 1.0x läuft
@export var sneak_anim_speed: float = 2.2
@export var run_above: float = 4.8           ## ab diesem Tempo wird aus Gehen Laufen ...
@export var walk_below: float = 4.0          ## ... und erst darunter wieder Gehen
@export var still_speed: float = 0.6         ## langsamer gilt die Figur im Wasser als ruhend
@export var launch_min_lock: float = 0.3     ## freier Flug, der noch länger dauert (s), zeigt den Kanonenflug
@export var land_min_fall: float = 0.6       ## ab dieser Fallhöhe (m) federt die Landung sichtbar ein
@export var squash_recover: float = 12.0
@export var carry_bone: StringName = &"hat"  ## auf diesem Knochen ruht ein getragener Gegenstand ...
@export var carry_bone_length: float = 0.33  ## ... so weit vom Knochenanfang (Modellmaß bis zur Hutkrone)

var player: Player
var talker: int = -1            ## wer gerade redet: 0 = Marlo, 1 = Odette, -1 = niemand (setzt PlayerIdleLife)
var climb_speed: float = 0.0    ## 0 = hält sich fest, sonst Klettertempo (setzt der Zustand Climb)
var _anim: AnimationPlayer
var _skeleton: Skeleton3D
var _carry_index: int = -1
var _state: StringName = &"Idle"
var _squash: Vector3 = Vector3.ONE
var _override_t: float = 0.0    # so lange läuft eine Pflicht-Einlage (Jubel, Niederlage): Zustandswechsel warten
var _soft_t: float = 0.0        # so lange läuft eine Einlage, die jede andere Bewegung sofort abbricht (Langeweile, Aufrappeln)
var _landing_t: float = 0.0     # so lange läuft noch die Lande-Animation


func setup(p: Player) -> void:
	player = p
	_anim = p.body.find_children("*", "AnimationPlayer", true, false).front() as AnimationPlayer
	_skeleton = p.body.find_children("*", "Skeleton3D", true, false).front() as Skeleton3D
	_carry_index = _skeleton.find_bone(carry_bone) if _skeleton else -1
	if _anim:
		for n: StringName in AnimRules.LOOPING:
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
	_update(delta)


func squash(s: Vector3) -> void:
	_squash = s


## Drehung des Körpers unabhängig von der Blickrichtung: kippen (Salto, Rolle), um die Hochachse drehen (Stampfer) und um die eigene
## Längsachse rollen (Torpedo).
func set_body_spin(pitch: float, yaw: float = 0.0, roll: float = 0.0) -> void:
	player.body.basis = Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch) * Basis(Vector3.UP, roll)


## Nachschwingen eines Körperteils aus- und einschalten (Knoten unter dem Skelett, z. B. "SchwingRucksack"): Im Flug hält Marlo
## Odettes Krallen – schwingt der Rucksack nach, an dem sie hängt, rutschen sie ihm aus den Händen.
func set_wobble(node_name: String, on: bool) -> void:
	var m: SkeletonModifier3D = _skeleton.get_node_or_null(node_name) as SkeletonModifier3D if _skeleton else null
	if m:
		m.active = on


func set_climb_speed(v: float) -> void:
	climb_speed = clampf(v, 0.0, 1.5)


## Name und Zeit der laufenden Animation (für Schritte, Langeweile).
func current() -> StringName:
	return _anim.current_animation if _anim else &""


func clip_time() -> float:
	return _anim.current_animation_position if _anim and _anim.is_playing() else 0.0


## Pflicht-Einlage (z. B. "Cheer") für eine feste Zeit; Zustandswechsel warten solange.
func play_override(anim_name: StringName, duration: float, blend: float = 0.1) -> void:
	_override_t = duration
	_soft_t = 0.0
	_play(anim_name, blend)


## Einlage im Stand (z. B. "IdleStretch"): läuft einmal durch, jede andere Bewegung bricht sie ab.
func play_soft(anim_name: StringName, blend: float = 0.2) -> void:
	if _anim and _anim.has_animation(anim_name):
		_override_t = 0.0
		_soft_t = _anim.get_animation(anim_name).length
		_play(anim_name, blend)


## Stelle in der Welt, auf der ein getragener Gegenstand ruht (Marlos Hutkrone – sie geht mit jeder Bewegung mit).
func carry_point() -> Vector3:
	if _carry_index < 0:
		return player.global_position + Vector3.UP * 1.8
	return _skeleton.global_transform * (_skeleton.get_bone_global_pose(_carry_index) * Vector3(0.0, carry_bone_length, 0.0))


func _on_state_changed(state_name: StringName) -> void:
	_state = state_name
	_soft_t = 0.0
	if _override_t > 0.0 or (state_name in AnimRules.GROUND and _landing_t > 0.0):
		return
	var want: StringName = AnimRules.entry(self, state_name)
	if want != &"":
		_play(want, ground_blend if state_name in AnimRules.GROUND else (calm_blend if want == &"Fall" else blend_time))


func _on_landed(_jump_height: float) -> void:
	var fall: float = player.peak_y - player.global_position.y
	if _override_t <= 0.0 and fall >= land_min_fall and player.carrying == null and player.motor.horizontal_velocity().length() < walk_below:
		_landing_t = _anim.get_animation(&"Land").length if _anim and _anim.has_animation(&"Land") else 0.0
		_soft_t = 0.0
		_play(&"Land", 0.04)


func _update(delta: float) -> void:
	if _anim == null:
		return
	if _override_t > 0.0:
		_override_t -= delta
		if _override_t <= 0.0:
			_on_state_changed(_state)   # Pflicht-Einlage vorbei: zurück zur Animation des Zustands
		return
	_soft_t = maxf(_soft_t - delta, 0.0)
	var grounded: bool = _state in AnimRules.GROUND
	if grounded and _landing_t > 0.0 and _state == &"Idle":
		return   # die Landung federt noch aus
	if grounded:
		_landing_t = 0.0
	var want: StringName = AnimRules.living(self, _state, _anim.current_animation)
	if _soft_t > 0.0 and want == &"Idle":
		_anim.speed_scale = 1.0
		return   # die Einlage läuft weiter, solange sonst nur Stehen dran wäre
	_soft_t = 0.0
	if want != &"" and want != _anim.current_animation:
		_play(want, ground_blend if grounded else calm_blend)
	_anim.speed_scale = AnimRules.speed(self, _anim.current_animation)


func _play(anim_name: StringName, blend: float = -1.0) -> void:
	if _anim and _anim.has_animation(anim_name):
		_anim.play(anim_name, blend if blend >= 0.0 else blend_time)
