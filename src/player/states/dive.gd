extends PlayerState
## Tauchen: frei im Wasser bewegen. Springen = aufwärts, Ducken = abwärts, Angriff = Torpedo-Stoß.
## Erreicht Rusty die Oberfläche, schwimmt er dort weiter.


func enter(_msg: Dictionary) -> void:
	if player.velocity.y > -1.0:
		player.velocity.y = -2.5  # kleiner Abtauch-Schwung


func physics_update(delta: float) -> void:
	var p: Player = player
	var c: MovementConfig = cfg()
	var swim: PlayerSwim = p.swim
	if swim.water == null:
		machine.transition_to(&"Air", {})
		return
	p.motor.accelerate_to(p.move_input * c.dive_speed, c.dive_speed * 3.0, delta)
	p.motor.face_towards(p.move_input, delta)
	var vy: float = 0.4  # leichter Auftrieb
	if p.held(&"jump"):
		vy = c.dive_vertical_speed
	elif p.held(&"crouch"):
		vy = -c.dive_vertical_speed
	p.velocity.y = move_toward(p.velocity.y, vy, 10.0 * delta)
	var moving: float = clampf(p.move_input.length(), 0.0, 1.0)
	p.anim.set_body_spin(lerpf(-0.3, -1.25, moving) + clampf(-p.velocity.y * 0.12, -0.4, 0.4))
	p.jump_buffer_t = 0.0
	if p.pressed(&"attack"):
		machine.transition_to(&"Torpedo")
	elif swim.depth() < c.swim_float_depth + 0.05 and p.velocity.y > 0.0:
		machine.transition_to(&"Swim")


func exit() -> void:
	player.anim.set_body_spin(0.0)
