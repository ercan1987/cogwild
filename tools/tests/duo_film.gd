extends Node3D
## Bildfolgen der Duo-Animationen: godot ... duo_film.tscn -- <ordner> <ansicht> <schritt> <Animation> [Animation ...]
## ansicht: vorn | seite | hinten | spiel | kopf (nah an Marlos Gesicht) | odette (nah an ihrem Gesicht); schritt: jedes wievielte Bild (bei 30 Bildern je Sekunde). Dateien <Animation>_<nr>.png.
## Das Nachschwingen (BoneWobble) rechnet dabei mit festem Zeitschritt, damit die Bilder unabhängig vom Rechner sind.

const VIEWS: Dictionary[String, Vector3] = {"vorn": Vector3(2.6, 1.5, -5.6), "seite": Vector3(6.4, 1.3, 0.3), "hinten": Vector3(-2.4, 2.0, 5.6), "spiel": Vector3(0.0, 4.6, 8.6), "kopf": Vector3(0.7, 2.0, -3.0), "odette": Vector3(-1.5, 2.0, -0.1)}
const LOOK_AT: Dictionary[String, Vector3] = {"kopf": Vector3(0.0, 1.95, 0.0), "odette": Vector3(0.0, 1.72, 0.62)}
const FPS: float = 30.0


func _ready() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0]
	var step: int = maxi(int(args[2]), 1)
	var world: WorldEnvironment = WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color(0.62, 0.80, 0.94)
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(0.85, 0.85, 0.95)
	world.environment.ambient_light_energy = 0.75
	add_child(world)
	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-42.0, 150.0, 0.0)
	add_child(sun)
	var floor_mesh: MeshInstance3D = MeshInstance3D.new()
	var plane: PlaneMesh = PlaneMesh.new()
	plane.size = Vector2(7.0, 7.0)
	floor_mesh.mesh = plane
	var mat: StandardMaterial3D = StandardMaterial3D.new()
	mat.albedo_color = Color(0.55, 0.72, 0.60)
	floor_mesh.material_override = mat
	add_child(floor_mesh)
	var duo: Node3D = (load("res://scenes/characters/helden_spiel.tscn") as PackedScene).instantiate() as Node3D
	add_child(duo)
	var cam: Camera3D = Camera3D.new()
	cam.fov = 32.0
	add_child(cam)
	cam.position = VIEWS[args[1]]
	cam.look_at(LOOK_AT.get(args[1], Vector3(0.0, 1.25, 0.0)))
	if args[1] == "odette":
		cam.fov = 22.0
	var player: AnimationPlayer = duo.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	(duo as DuoLook).freeze_time(float(step) / FPS)
	for anim: String in args.slice(3):
		if not player.has_animation(anim):
			print("fehlt: ", anim)
			continue
		var length: float = player.get_animation(anim).length
		var count: int = int(round(length * FPS)) / step
		player.play(anim)
		player.pause()
		for lead: int in 8:   # Vorlauf, damit das Nachschwingen eingeschwungen ist
			player.seek(fposmod(float(lead - 8) * float(step) / FPS, length), true)
			await get_tree().process_frame
		for i: int in count:
			player.seek(float(i * step) / FPS, true)
			await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/%s_%02d.png" % [out, anim, i])
		print(anim, ": ", count, " Bilder, Länge ", length)
	get_tree().quit()
