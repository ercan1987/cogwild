class_name BossMoves
extends Node
## Bewegungen und Angriffe von Kapitän Rostzange: seitliches Kreisen, Scheren-Hieb mit Schockwelle,
## Kanonensalve, Wirbel-Attacke. Der Boss (BossRostzange) entscheidet, wann was passiert.

@export var slam_reach: float = 3.0
@export var slam_radius: float = 3.4
@export var spin_speed: float = 13.0
@export var ball_scene: PackedScene = preload("res://scenes/gameplay/projectiles/cannonball.tscn")

var boss: BossRostzange
var _shots: int = 0
var _dash: int = 0
var _dash_dir: Vector3


func face(target: Vector3, delta: float, rate: float = 4.0) -> void:
	var d: Vector3 = target - boss.global_position
	boss.visual.rotation.y = lerp_angle(boss.visual.rotation.y, atan2(-d.x, -d.z), 1.0 - exp(-rate * delta))


func forward() -> Vector3:
	return -boss.visual.global_basis.z.normalized() * Vector3(1, 0, 1)


## Seitliches Kreisen um die Arenamitte; gibt nach einer Weile den nächsten Angriff zurück (-1 = weiter kreisen).
func roam(p: Player, delta: float, phase: int, attacks: int, t: float) -> int:
	var a: float = Time.get_ticks_msec() / 1000.0 * (0.5 + 0.25 * phase)
	var goal: Vector3 = boss.center + Vector3(cos(a), 0, sin(a)) * boss.orbit_radius
	boss.global_position = boss.global_position.move_toward(goal, delta * (3.0 + phase))
	face(p.global_position, delta)
	boss.claw_l.rotation.x = lerpf(boss.claw_l.rotation.x, 0.15 + sin(t * 6.0) * 0.1, delta * 5.0)
	boss.claw_r.rotation.x = lerpf(boss.claw_r.rotation.x, 0.15 - sin(t * 6.0) * 0.1, delta * 5.0)
	if t < 3.2 - phase * 0.5:
		return -1
	if phase >= 3 and attacks % 2 == 1:
		return BossRostzange.S.SPIN
	if phase >= 2 and attacks % 2 == 0:
		return BossRostzange.S.VOLLEY
	return BossRostzange.S.WINDUP


## Scheren schlagen in den Sand: Schockwelle vor dem Boss, danach stecken sie fest.
func slam(p: Player) -> void:
	boss.claw_l.rotation.x = -0.5
	boss.claw_r.rotation.x = -0.5
	var impact: Vector3 = boss.global_position + forward() * slam_reach
	boss.sand.global_position = impact + Vector3.UP * 0.2
	boss.sand.restart()
	EventBus.camera_shake.emit(0.35)
	if p.is_on_floor() and p.global_position.distance_to(impact) < slam_radius:
		p.damage.take_hit(1, impact)


## Drei Kanonenkugeln im Abstand von 0,6 s auf Rusty. true = Salve beendet.
func volley(p: Player, t: float) -> bool:
	if t < 0.1:
		_shots = 0
	face(p.global_position, get_physics_process_delta_time(), 8.0)
	if _shots < 3 and t > 0.4 + _shots * 0.6:
		_shots += 1
		var from: Vector3 = boss.global_position + Vector3.UP * 4.0
		var target: Vector3 = p.global_position + p.velocity * 0.3 * Vector3(1, 0, 1)
		var ft: float = 1.1
		var v: Vector3 = (target - from) / ft
		v.y = (target.y - from.y + 0.5 * 20.0 * ft * ft) / ft
		var ball: Cannonball = ball_scene.instantiate() as Cannonball
		boss.get_parent().add_child(ball)
		ball.launch(from, v, 20.0)
	return _shots >= 3 and t > 2.4


## Wirbel: dreimal aufdrehen und auf Rusty zurasen. true = fertig (danach ist er schwindelig).
func spin(p: Player, t: float, delta: float) -> bool:
	if t < delta * 1.5:
		_dash = 0
	var local: float = t - _dash * 1.6
	boss.visual.rotation.y += delta * (8.0 if local < 0.5 else 18.0)
	if local < 0.5:
		_dash_dir = ((p.global_position - boss.global_position) * Vector3(1, 0, 1)).normalized()
	elif local < 1.6:
		var next: Vector3 = boss.global_position + _dash_dir * spin_speed * delta
		if next.distance_to(boss.center) < boss.arena_radius - 2.0:
			boss.global_position = next
	else:
		_dash += 1
	return _dash >= 3


## Treffer-Reaktion: Panzer federt, Kamera wackelt, Rusty fliegt vom Panzer.
func react_to_hit(p: Player) -> void:
	EventBus.camera_shake.emit(0.4)
	var tw: Tween = boss.create_tween()
	tw.tween_property(boss.visual, "scale", Vector3(1.25, 0.7, 1.25), 0.08)
	tw.tween_property(boss.visual, "scale", Vector3.ONE, 0.4).set_trans(Tween.TRANS_ELASTIC)
	if p:
		p.velocity = (p.global_position - boss.global_position).normalized() * 8.0 * Vector3(1, 0, 1) + Vector3.UP * 12.0


## Berührung tut weh – außer Rusty steht oben auf dem Panzer (beim Wirbeln tut alles weh).
func contact_damage(p: Player, spinning: bool) -> void:
	for b: Node3D in boss.hurtbox.get_overlapping_bodies():
		if b == p and (spinning or p.global_position.y < boss.global_position.y + BossRostzange.SHELL_TOP - 0.3):
			p.damage.take_hit(1, boss.global_position)
