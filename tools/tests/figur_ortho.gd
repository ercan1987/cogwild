extends Node
## Deckungsgleiches Prüfbild zur Vorlage: Figur gerade von vorn ohne Perspektive, Bildausschnitt in Modellmaßen.
## godot ... figur_ortho.tscn -- <ordner> <marlo|odette> <name> <mitte_x> <mitte_z> <höhe> [winkel]. Die Größe des Fensters (--resolution)
## bestimmt die Bildpunkte; so liegt das Bild Punkt für Punkt auf dem Ausschnitt der Vorlage (siehe tools/blender/marlo/vorlage_marlo.py).


func _ready() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var st: Turntable = (load("res://scenes/characters/%s_buehne.tscn" % args[1]) as PackedScene).instantiate() as Turntable
	st.auto_speed = 0.0
	st.angle = float(args[6]) if args.size() > 6 else 0.0
	add_child(st)
	for part: String in ["Buehne", "Wasser", "Bedienung"]:
		if st.has_node(part):
			st.get_node(part).set(&"visible", false)
	var env: Environment = (st.get_node(^"WorldEnvironment") as WorldEnvironment).environment
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#fbeed8")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.fog_enabled = false
	var cam: Camera3D = Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = float(args[5])
	cam.near = 0.1
	cam.far = 40.0
	cam.position = Vector3(float(args[3]), float(args[4]), 12.0)
	add_child(cam)
	for i: int in 5:
		cam.make_current()
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [args[0], args[2]])
	get_tree().quit()
