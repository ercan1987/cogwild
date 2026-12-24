extends Node
## Bilder der Figurenbühne: godot ... marlo_shot.tscn -- <ordner>. Winkel vorn, schräg, Seite, hinten, Gesicht.


func _ready() -> void:
	var out: String = OS.get_cmdline_user_args()[0] if not OS.get_cmdline_user_args().is_empty() else "user://"
	var st: Turntable = (load("res://scenes/characters/marlo_buehne.tscn") as PackedScene).instantiate() as Turntable
	st.auto_speed = 0.0
	add_child(st)
	print("Renderer ", RenderingServer.get_current_rendering_method())
	for v: Array in [["vorn", 0.0, 5.6, 0.06], ["schraeg", 0.55, 5.6, 0.10], ["seite", 1.57, 6.4, 0.06], ["hinten", 2.7, 5.6, 0.14], ["gesicht", 0.30, 2.5, 0.02]]:
		st.angle = v[1]; st.distance = v[2]; st.pitch = v[3]
		for i: int in 4:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, v[0]])
	get_tree().quit()
