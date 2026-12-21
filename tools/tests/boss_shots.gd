extends Node
## Screenshots Bosskampf (nur lokal).
var out: String = "/home/claude/shots_p3/"
func _ready() -> void:
	_run.call_deferred()
func _shot(n: String) -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(out + n + ".png")
func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
func _tap(a: StringName) -> void:
	var ev: InputEventAction = InputEventAction.new(); ev.action = a; ev.pressed = true
	Input.parse_input_event(ev); await _wait(0.08)
	var up: InputEventAction = InputEventAction.new(); up.action = a; up.pressed = false
	Input.parse_input_event(up); await _wait(0.1)
func _run() -> void:
	var lv: Node3D = (load("res://scenes/levels/klapperklippen.tscn") as PackedScene).instantiate()
	add_child(lv)
	var p: Player = lv.get_node("Player")
	var boss: BossRostzange = lv.get_node("Hafen/Rostzange")
	await _wait(0.8)
	p.global_position = boss.center + Vector3(-8, 0.3, 0); p.facing = PI * 0.5
	await _wait(1.2)
	await _shot("e1_intro")
	while boss.state == BossRostzange.S.TALK:
		await _tap(&"jump"); await _wait(0.2)
	await _wait(0.6)
	await _shot("e1b_kampf")
	while boss.state != BossRostzange.S.WINDUP:
		GameState.heal_full(); await _wait(0.05)
	await _wait(0.5)
	await _shot("e2_ausholen")
	while not boss.vulnerable:
		await _wait(0.05)
	await _wait(0.3)
	await _shot("e3_scheren_im_sand")
	p.global_position = boss.hit_position() + Vector3(0, 0.3, 0)
	await _wait(0.6)
	await _shot("e4_auf_dem_panzer")
	get_tree().quit()
