class_name BossRostzange
extends Triggerable
## Kapitän Rostzange (Boss Welt 1, Sandburg-Arena). Drei Phasen à zwei Treffer:
## 1 Scheren-Hieb, 2 zusätzlich Kanonensalven, 3 zusätzlich Wirbel-Attacken mit anschließendem Schwindel.
## Verwundbar nur, wenn die Scheren im Sand stecken bzw. er schwindelig ist: dann auf den Panzer und stampfen.

enum S { WAIT, TALK, ROAM, WINDUP, STUCK, VOLLEY, SPIN, DIZZY, DONE }

@export var arena_radius: float = 10.5
@export var orbit_radius: float = 5.5
@export var hits_per_phase: int = 2
@export var reward_target: NodePath
@export var intro_ids: PackedStringArray = ["boss_intro_1", "boss_intro_2", "boss_intro_3"]
@export var outro_ids: PackedStringArray = ["boss_outro_1", "boss_outro_2"]

const SHELL_TOP: float = 2.65

@onready var visual: Node3D = $Visual
@onready var claw_l: Node3D = $Visual/Model/claw_l
@onready var claw_r: Node3D = $Visual/Model/claw_r
@onready var hurtbox: Area3D = $Hurtbox
@onready var moves: BossMoves = $Moves
@onready var sand: CPUParticles3D = $Sand

var state: S = S.WAIT
var phase: int = 1
var hits: int = 0
var vulnerable: bool = false
var t: float = 0.0
var center: Vector3
var _attacks: int = 0


func _ready() -> void:
	add_to_group(&"poundable")
	center = global_position
	hurtbox.collision_layer = 0
	hurtbox.collision_mask = 2
	moves.boss = self
	EventBus.dialogue_finished.connect(_on_dialogue_finished)
	EventBus.player_defeated.connect(_reset)


func player() -> Player:
	return get_tree().get_first_node_in_group(&"player") as Player


func hit_position() -> Vector3:
	return global_position + Vector3.UP * SHELL_TOP


func _physics_process(delta: float) -> void:
	t += delta
	var p: Player = player()
	if p == null or state == S.DONE:
		return
	match state:
		S.WAIT:
			if p.global_position.distance_to(center) < arena_radius:
				_go(S.TALK)
				EventBus.dialogue_requested.emit(intro_ids, self)
		S.ROAM:
			var next: int = moves.roam(p, delta, phase, _attacks, t)
			if next >= 0:
				_attacks += 1
				_go(next as S)
		S.WINDUP:
			claw_l.rotation.x = lerpf(claw_l.rotation.x, 1.1, delta * 6.0)
			claw_r.rotation.x = claw_l.rotation.x
			if t > 0.9 - phase * 0.12:
				moves.slam(p)
				_go(S.STUCK)
		S.STUCK, S.DIZZY:
			vulnerable = true
			visual.rotation.z = sin(t * 9.0) * (0.08 if state == S.DIZZY else 0.03)
			if t > 2.8 - phase * 0.3:
				_end_vulnerable()
		S.VOLLEY:
			if moves.volley(p, t):
				_go(S.ROAM)
		S.SPIN:
			if moves.spin(p, t, delta):
				_go(S.DIZZY)
	moves.contact_damage(p, state == S.SPIN)


func _go(s: S) -> void:
	state = s
	t = 0.0
	vulnerable = false


## Bohrer-Stampfer trifft den Panzer (PlayerCombat.pound_shockwave ruft das für "poundable" auf).
func on_pound(by: Node) -> void:
	if not vulnerable or (by as Node3D).global_position.y < global_position.y + SHELL_TOP - 0.6:
		return
	hits += 1
	moves.react_to_hit(by as Player)
	if hits >= hits_per_phase:
		hits = 0
		phase += 1
		if phase > 3:
			_defeated()
			return
		EventBus.hud_message.emit("boss_phase%d" % phase)
	_show_bar()
	_end_vulnerable()


func _end_vulnerable() -> void:
	visual.rotation.z = 0.0
	_go(S.ROAM)


func _on_dialogue_finished(source: Node) -> void:
	if source != self:
		return
	if state == S.TALK:
		_show_bar()
		EventBus.hud_message.emit("boss_hint")
		_go(S.ROAM)
	elif state == S.DONE:
		complete()
		get_node(reward_target).call(&"trigger")
		var tw: Tween = create_tween()
		tw.tween_property(self, "global_position", global_position + Vector3(25, -3, 15), 2.5).set_trans(Tween.TRANS_QUAD)
		tw.tween_callback(hide)


func _defeated() -> void:
	_go(S.DONE)
	remove_from_group(&"poundable")
	EventBus.boss_health.emit("boss_name", 0, 3 * hits_per_phase, false)
	EventBus.dialogue_requested.emit(outro_ids, self)


func _show_bar() -> void:
	EventBus.boss_health.emit("boss_name", (3 - phase) * hits_per_phase + hits_per_phase - hits, 3 * hits_per_phase, true)


func _reset() -> void:
	if state == S.DONE:
		return
	phase = 1
	hits = 0
	global_position = center
	EventBus.boss_health.emit("boss_name", 0, 0, false)
	_go(S.WAIT)
