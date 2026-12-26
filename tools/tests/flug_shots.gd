extends Node
## Der Flug (Odette trägt Marlo) im Level: Bilder aus der Spielkamera beim Zupacken, Abheben, Steigen, Vorwärtsfliegen, in der Kurve,
## von der Seite, von vorn, beim Sinken.
## godot --fixed-fps 30 ... flug_shots.tscn -- <ordner> [berg|trainingsplatz|…]


func _ready() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0] if args.size() > 0 else "user://"
	CameraFlight.allowed = false                        # kein Einstiegsflug der Kamera: Die Figur soll sofort steuerbar sein
	var level: Node = (load("res://scenes/levels/%s.tscn" % (args[1] if args.size() > 1 else "berg")) as PackedScene).instantiate()
	add_child(level)
	await _wait(2.5)
	if level.has_node(^"DebugOverlay"):
		level.get_node(^"DebugOverlay").set(&"visible", false)
	GameState.unlock(&"flight", false)
	var rig: CameraRig = get_tree().get_first_node_in_group(&"camera_rig") as CameraRig
	Input.action_press(&"jump")
	await _wait(0.1)
	Input.action_release(&"jump")
	await _wait(0.15)
	Input.action_press(&"jump")                       # in der Luft noch einmal Springen und halten: Odette packt zu
	await _wait(0.2)
	await _shot(out, "0_zupacken")
	await _wait(0.2)
	await _shot(out, "1_abheben")
	await _wait(1.3)
	await _shot(out, "2_steigt")
	Input.action_press(&"move_forward")
	await _wait(2.2)
	await _shot(out, "3_fliegt")
	Input.action_press(&"move_right")                 # Kurve: Marlo schwingt nach außen
	await _wait(0.7)
	await _shot(out, "3b_kurve")
	Input.action_release(&"move_right")
	rig.yaw += PI * 0.5; rig.yaw_goal = rig.yaw
	await _wait(0.5)
	await _shot(out, "4_seite")
	rig.yaw += PI * 0.42; rig.yaw_goal = rig.yaw
	await _wait(0.5)
	await _shot(out, "5_vorn")
	Input.action_release(&"move_forward")
	Input.action_release(&"jump")
	rig.yaw -= PI * 0.92; rig.yaw_goal = rig.yaw
	await _wait(1.6)
	await _shot(out, "6_sinkt")
	get_tree().quit()


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _shot(out: String, name: String) -> void:
	var player: Player = get_tree().get_first_node_in_group(&"player") as Player
	print(name, ": ", player.state_machine.state_name(), ", Animation ", player.anim.current(), ", Höhe %.1f" % player.global_position.y)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, name])
