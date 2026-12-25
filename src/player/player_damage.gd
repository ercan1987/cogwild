class_name PlayerDamage
extends Node
## Treffer, Unverwundbarkeit, Herunterfallen und Niederlage.
## Merkt sich laufend die letzte sichere Bodenposition, damit ein Sturz nicht zum Level-Start zurückwirft.
## Der letzte Treffer am Boden zeigt erst den Zusammenbruch (Animation "Defeat"), dann geht es am Rücksetzpunkt mit "Recover" weiter.

@export var invulnerable_time: float = 1.5
@export var knockback_speed: float = 6.0
@export var knockback_up: float = 7.0
@export var safe_ground_interval: float = 0.4
@export var collapse_time: float = 1.9   ## so lange liegt die Figur nach dem letzten Treffer am Boden, bevor es am Rücksetzpunkt weitergeht

var player: Player
var _down: bool = false   # bricht gerade zusammen: keine weiteren Treffer
var _invulnerable_t: float = 0.0
var _safe: Transform3D
var _has_safe: bool = false
var _safe_t: float = 0.0


func _physics_process(delta: float) -> void:
	if player == null:
		return
	if _invulnerable_t > 0.0:
		_invulnerable_t -= delta
		player.body.visible = _invulnerable_t <= 0.0 or fmod(_invulnerable_t, 0.16) > 0.08
	_track_safe_ground(delta)


func is_invulnerable() -> bool:
	return _invulnerable_t > 0.0


## Treffer von einer Gefahr oder einem Gegner an Position from_pos.
func take_hit(amount: int, from_pos: Vector3) -> void:
	if _down or is_invulnerable() or player.state_machine.state_name() == &"Hurt":
		return
	EventBus.player_hurt.emit(amount)
	if GameState.damage(amount):
		_defeat(player.is_on_floor())
		return
	var away: Vector3 = player.global_position - from_pos
	away.y = 0.0
	if away.length() < 0.01:
		away = -player.motor.forward()
	player.state_machine.transition_to(&"Hurt", {"push": away.normalized() * knockback_speed + Vector3.UP * knockback_up})
	_invulnerable_t = invulnerable_time


## Aus der Welt gefallen: 1 Segment Abzug, zurück auf den letzten sicheren Boden.
func fell_out() -> void:
	if _down:
		return
	EventBus.player_hurt.emit(1)
	if GameState.damage(1):
		_defeat()
		return
	player.respawn(_safe if _has_safe else null)
	_invulnerable_t = invulnerable_time


## Keine Luft mehr: 1 Segment Abzug ohne Rückstoß.
func drown_tick() -> void:
	EventBus.player_hurt.emit(1)
	if GameState.damage(1):
		_defeat()


func _defeat(collapse: bool = false) -> void:
	EventBus.player_defeated.emit()
	if collapse:   # am Boden besiegt: erst hinplumpsen und zusammensacken
		_down = true
		player.set_locked(&"defeat", true)
		player.state_machine.transition_to(&"Idle")
		player.anim.play_override(&"Defeat", collapse_time, 0.06)
		await get_tree().create_timer(collapse_time, false).timeout
		player.set_locked(&"defeat", false)
		_down = false
	GameState.heal_full()
	_has_safe = false
	player.respawn()
	player.anim.play_soft(&"Recover", 0.0)
	_invulnerable_t = invulnerable_time


func _track_safe_ground(delta: float) -> void:
	_safe_t -= delta
	if _safe_t > 0.0 or not player.is_on_floor():
		return
	var floor_body: Object = player.get_last_slide_collision().get_collider() if player.get_slide_collision_count() > 0 else null
	if floor_body is StaticBody3D and not (floor_body as Node).is_in_group("unsafe_ground"):
		_safe = Transform3D(Basis(), player.global_position + Vector3.UP * 0.2)
		_has_safe = true
		_safe_t = safe_ground_interval
