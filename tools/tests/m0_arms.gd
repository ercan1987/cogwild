extends "res://tools/tests/m0_check.gd"
## Nur die Uhrwerk-Arme im Kuckucksstumpf (Fehlersuche, nur lokal).

func _run() -> void:
	lv = (load("res://scenes/levels/moorprobe.tscn") as PackedScene).instantiate()
	add_child(lv)
	p = lv.get_node("Player"); rig = lv.get_node("CameraRig")
	await _wait(1.0)
	(lv.get_node("Stumpf/Uhrwerk") as Mechanism).trigger()
	await _wait(2.0)
	await _put(_polar(4.8, 270.0, 20.0))
	print("start ", p.global_position, " floor ", p.is_on_floor())
	for i in 3:
		var ok: bool = false
		if i == 0:
			ok = await _board(1, 22.0)
		else:
			ok = await _jump_track(i + 1, [22.0, 23.85, 25.7][i])
		print("arm ", i + 1, " ok ", ok, " pos ", p.global_position.snapped(Vector3.ONE * 0.1), " r ", Vector2(p.global_position.x - SX, p.global_position.z - SZ).length(), " state ", _state())
		await _wait(0.5)
		print("   nach 0.5 s ", p.global_position.snapped(Vector3.ONE * 0.1), " floor ", p.is_on_floor())
		if not ok: break
	get_tree().quit()


func _jump_to(to: Vector3, flutter: bool = true) -> bool:
	var me: float = rad_to_deg(atan2(p.global_position.z - SZ, p.global_position.x - SX))
	print("  Sprung bei Winkel %.0f, Arm1 %.0f Arm2 %.0f, Ziel %s" % [me, _arm_deg(1), _arm_deg(2), to.snapped(Vector3.ONE * 0.1)])
	var ok: bool = await super(to, flutter)
	return ok

