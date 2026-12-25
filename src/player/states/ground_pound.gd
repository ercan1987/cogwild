extends PlayerState
## Bohrer-Stampfer: 0,3 s Drehung in der Luft, dann senkrecht mit 30 m/s nach unten,
## Druckwelle beim Aufprall, kurze Erholung.

enum Phase { SPIN, DROP, RECOVER }

var _phase: Phase = Phase.SPIN
var _land_time: float = 0.0


func enter(_msg: Dictionary) -> void:
	_phase = Phase.SPIN
	player.velocity = Vector3.ZERO
	player.pump.pump([&"od_body"], cfg().odette_pound_scale, cfg().pound_spin_time + 0.45)      # Odette bohrt groß voran


func physics_update(_delta: float) -> void:
	var p: Player = player
	var c: MovementConfig = cfg()
	match _phase:
		Phase.SPIN:
			p.velocity = Vector3.ZERO
			p.anim.set_body_spin(0.0, time / c.pound_spin_time * TAU * 2.0)
			if time >= c.pound_spin_time:
				_phase = Phase.DROP
				p.anim.set_body_spin(0.0)
				p.anim.squash(Vector3(0.75, 1.3, 0.75))
		Phase.DROP:
			p.velocity = Vector3(0.0, -c.pound_speed, 0.0)
			if p.is_on_floor():
				_phase = Phase.RECOVER
				_land_time = time
				p.on_landed()
				p.anim.squash(Vector3(1.7, 0.45, 1.7))
				p.anim.play_override(&"PoundLand", c.pound_recover_time, 0.03)
				p.combat.pound_shockwave()
				p.hitstop_t = c.pound_hitstop
				EventBus.player_pounded.emit(p.global_position, p.get_floor_normal())
		Phase.RECOVER:
			p.velocity = Vector3.ZERO
			if time - _land_time >= c.pound_recover_time:
				machine.transition_to(p.ground_state())


func exit() -> void:
	player.anim.set_body_spin(0.0)
