extends Node
## Automatischer Testlauf (nur lokal, nicht im Export): klickt sich durchs Spiel und macht Screenshots.
## Start: godot --path . -- --autotest

var main: Node
var out := "/home/claude/shots/"
var steps: Array = []


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(out)
	main = Game.main
	_run()


func shot(name: String) -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	var img := get_viewport().get_texture().get_image()
	img.save_png(out + name + ".png")
	print("SHOT ", name)


func wait(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout


func skip_dialogue() -> void:
	for k in 40:
		if main.in_dialogue:
			break
		await wait(0.1)
	for i in 60:
		if not main.in_dialogue:
			return
		main._advance()
		main._advance()
		await get_tree().process_frame


func hold(action: String, s: float) -> void:
	Input.action_press(action)
	await wait(s)
	Input.action_release(action)


func tp(x: float, z: float, yaw := 0.0, yoff := 0.5) -> void:
	var p: Vector3 = main.world.at(x, z, yoff)
	main.player.teleport(p, yaw)
	await wait(0.6)


func _run() -> void:
	await wait(1.5)
	await shot("01_title")
	Game.wipe()
	main.start_game(true)
	await wait(2.2)
	await shot("02_hub_intro_dialog")
	await skip_dialogue()
	await wait(0.5)
	await shot("03_hub_start")
	await hold("up", 1.2)
	await shot("04_hub_running")
	# Opa Kurbel
	await tp(-6, 8, 0.0)
	main.player._interact()
	await wait(0.6)
	await shot("05_kurbel_dialog")
	await skip_dialogue()
	await wait(2.5)
	# Salto testen
	Input.action_press("crouch")
	await wait(0.2)
	Input.action_press("jump")
	await wait(0.35)
	await shot("06_salto")
	Input.action_release("jump")
	Input.action_release("crouch")
	await wait(1.2)
	# Flattern
	Input.action_press("jump")
	await wait(0.9)
	await shot("07_flutter")
	Input.action_release("jump")
	await wait(1.0)
	# Tutorial-Zahnrad einsammeln
	await tp(-31, -27, 0.0, 0.6)
	await hold("up", 0.5)
	await wait(1.0)
	await shot("08_gear_celebrate")
	await wait(3.5)
	await skip_dialogue()
	# Schuppen & Automat
	await tp(-26, 10, deg_to_rad(70.0))
	await shot("09_shed")
	main.start_arcade()
	await wait(0.5)
	Input.action_press("jump")
	await wait(0.1)
	Input.action_release("jump")
	Input.action_press("shoot")
	Input.action_press("left")
	await wait(2.5)
	await shot("10_arcade")
	Input.action_release("shoot")
	Input.action_release("left")
	main.arcade.finished.emit(true)
	await wait(1.5)
	# Uhrwerk-Tor
	await tp(0, -46, 0.0)
	await shot("11_gear_door")
	main.player._interact()
	await wait(0.5)
	await skip_dialogue()
	await wait(4.0)
	await shot("12_gear_door_open")
	# Pause
	main.toggle_pause()
	await wait(0.4)
	await shot("13_pause")
	main.toggle_pause()
	# Level 1
	main._load_world("level1", "start")
	await wait(1.2)
	await shot("14_level1_start")
	await skip_dialogue()
	await hold("up", 1.0)
	await shot("15_level1_run")
	await tp(10, 70.5, PI)
	main.player._interact()
	await wait(0.4)
	await skip_dialogue()
	await wait(2.5)
	await tp(40, -16, 0.0, 0.5)
	await shot("16_windmill")
	await tp(-40, -10, 0.0, 6.0)
	await wait(1.5)
	await shot("17_lake")
	Input.action_press("crouch")
	await wait(1.5)
	Input.action_release("crouch")
	await shot("18_underwater")
	await tp(-25, 52, PI, 0.5)
	await shot("19_spring_pad")
	await tp(-55, 56, PI, 0.5)
	await shot("20_cage")
	# Käfig öffnen
	var p := main.player as Node3D
	p.teleport(main.world.at(-48, 50, 3.0), 0.0)
	p._enter(p.S.POUND_SPIN)
	await wait(1.5)
	await wait(1.4)
	await shot("21_bruno_dialog")
	await skip_dialogue()
	await wait(0.5)
	# Zu Bruno wechseln
	Game.state.char = "bruno"
	p.set_char("bruno")
	await tp(-55, 40, 0.0)
	await shot("22_bruno")
	await tp(45, 22, PI * 0.8)
	await shot("23_muschel")
	await tp(24, 52, PI)
	await shot("24_bonus_barrel")
	var barrel: Node = null
	for n in main.world.get_children():
		if n.get("kind") == "bonus_barrel":
			barrel = n
	main.world.start_bonus(barrel)
	await wait(1.5)
	await shot("25_bonus_arena")
	await wait(1.0)
	main.world.end_bonus()
	await wait(1.5)
	main.player.teleport(Vector3(-8, main.world.C_TOP + 0.5, -52), 0.0)
	await wait(0.8)
	await shot("26_cliff_top")
	await tp(0, 30, PI, 0.5)
	main.cam.yaw = PI
	await wait(1.0)
	await shot("27_overview")
	print("AUTOTEST DONE")
	get_tree().quit()
