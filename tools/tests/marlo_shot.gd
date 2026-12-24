extends Node
## Bilder einer Figurenbühne: godot ... marlo_shot.tscn -- <ordner> <marlo|odette|helden> [zeigt|fliegt] [konzept] [offen|halb] [zu|halbzu].
## offen/halb öffnen Odettes Schnabel, zu/halbzu schließen Marlos Mund. Vorn, schräg, Seite, hinten, Gesicht.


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
	if bird and args.has("zeigt"):
		bird.pose = BirdLook.Pose.PRAESENTIEREN
	if bird and args.has("fliegt"):
		bird.pose = BirdLook.Pose.FLIEGEN
		(bird.get_node(^"Modell") as Node3D).position.y = bird.hover_height
	if bird and (args.has("offen") or args.has("halb")):   # Schnabel geöffnet
		bird.beak_open = 1.0 if args.has("offen") else 0.5
	var otter: OtterLook = st.get_node_or_null(^"Drehteller/Marlo") as OtterLook
	if otter and (args.has("zu") or args.has("halbzu")):   # Mund geschlossen
		otter.mouth_open = 0.0 if args.has("zu") else 0.5
	var d: float = st.distance
	var views: Array = [["vorn", 0.0, 1.0, 0.06], ["schraeg", 0.55, 1.0, 0.10], ["seite", 1.57, 1.1, 0.06], ["hinten", 2.7, 1.0, 0.14], ["gesicht", 0.25, 0.42, 0.02]]
	if args.has("konzept"):   # neutraler Hintergrund und Blickwinkel wie auf dem Konzeptblatt
		for part: String in ["Buehne", "Wasser"]:
			(st.get_node(part) as Node3D).visible = false
		var env: Environment = (st.get_node(^"WorldEnvironment") as WorldEnvironment).environment
		env.background_mode = Environment.BG_COLOR
		env.background_color = Color("#fbeed8")
		env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
		env.fog_enabled = false
		(st.get_node(st.camera) as Camera3D).fov = 14.0   # fast ohne Perspektive, wie gezeichnet
		d *= 2.62
		views = [["vorn", 0.34, 1.0, 0.02], ["schraeg", 0.80, 1.0, 0.02], ["seite", 1.57, 1.1, 0.02], ["hinten", 2.75, 1.0, 0.04], ["gesicht", 0.30, 0.36, 0.0], ["frontal", 0.0, 0.36, 0.0], ["profil", 1.5, 0.36, 0.0], ["kopf", 0.95, 0.36, 0.0], ["links", -1.1, 0.36, 0.0], ["halblinks", -0.55, 0.36, 0.0]]
	print("Renderer ", RenderingServer.get_current_rendering_method())
	for v: Array in views:
		st.angle = v[1]; st.distance = d * float(v[2]); st.pitch = v[3]
		if args.has("konzept") and float(v[2]) < 0.5:
			st.look_height = 1.52
			st.face_height = 1.52
			if who == "odette":   # ihr Kopf ist in den Maßen des Gesichtsausschnitts gebaut und steht um HEAD_SCALE kleiner (odette_scale.py)
				st.distance *= 0.8633
				st.look_height = 1.30 + 0.22 * 0.8633
				st.face_height = st.look_height
		for i: int in 4:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, v[0]])
	get_tree().quit()
