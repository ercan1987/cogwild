extends Node
## Bilder einer Figurenbühne: godot ... marlo_shot.tscn -- <ordner> <marlo|odette|helden> [fliegt]. Vorn, schräg, Seite, hinten, Gesicht.


func _ready() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0] if args.size() > 0 else "user://"
	var who: String = args[1] if args.size() > 1 else "marlo"
	var st: Turntable = (load("res://scenes/characters/%s_buehne.tscn" % who) as PackedScene).instantiate() as Turntable
	st.auto_speed = 0.0
	add_child(st)
	if st.has_node(^"Bedienung"):
		(st.get_node(^"Bedienung") as CanvasLayer).visible = false
	var bird: BirdLook = st.get_node_or_null(^"Drehteller/Odette") as BirdLook
	if bird and args.has("fliegt"):
		bird.flying = true
		(bird.get_node(^"Modell") as Node3D).position.y = bird.hover_height
	print("Renderer ", RenderingServer.get_current_rendering_method())
	var d: float = st.distance
	for v: Array in [["vorn", 0.0, d, 0.06], ["schraeg", 0.55, d, 0.10], ["seite", 1.57, d * 1.1, 0.06], ["hinten", 2.7, d, 0.14], ["gesicht", 0.25, d * 0.42, 0.02]]:
		st.angle = v[1]; st.distance = v[2]; st.pitch = v[3]
		for i: int in 4:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, v[0]])
	get_tree().quit()
