extends Node
## Marlo und Odette im Level: Bilder aus der Spielkamera beim Stehen, Laufen, Springen und Flattern.
## godot ... duo_level_shots.tscn -- <ordner> [trainingsplatz|klapperklippen|moorprobe]


func _ready() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0] if args.size() > 0 else "user://"
	var level: Node = (load("res://scenes/levels/%s.tscn" % (args[1] if args.size() > 1 else "trainingsplatz")) as PackedScene).instantiate()
	add_child(level)
	await get_tree().create_timer(2.5).timeout
	if level.has_node(^"DebugOverlay"):
		level.get_node(^"DebugOverlay").set(&"visible", false)
	var player: Player = get_tree().get_first_node_in_group(&"player") as Player
	print("Renderer ", RenderingServer.get_current_rendering_method(), ", Spieler: ", player, ", Bilder/s: ", Engine.get_frames_per_second())
	await _shot(out, "steht")
	Input.action_press(&"move_forward")
	await get_tree().create_timer(0.9).timeout
	await _shot(out, "laeuft")
	Input.action_press(&"jump")
	await get_tree().create_timer(0.25).timeout
	await _shot(out, "springt")
	Input.action_release(&"jump")
	await get_tree().create_timer(0.1).timeout
	Input.action_press(&"jump")                    # in der Luft noch einmal Sprung und halten: Flattern
	await get_tree().create_timer(0.3).timeout
	await _shot(out, "flattert")
	Input.action_release(&"jump")
	Input.action_release(&"move_forward")
	await get_tree().create_timer(1.2).timeout
	Input.action_press(&"attack")
	await get_tree().create_timer(0.12).timeout
	await _shot(out, "hieb")
	Input.action_release(&"attack")
	print("Bilder/s am Ende: ", Engine.get_frames_per_second())
	get_tree().quit()


func _shot(out: String, name: String) -> void:
	var anim: AnimationPlayer = get_tree().get_first_node_in_group(&"player").find_children("*", "AnimationPlayer", true, false).front() as AnimationPlayer
	print(name, ": Animation ", anim.current_animation)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, name])
