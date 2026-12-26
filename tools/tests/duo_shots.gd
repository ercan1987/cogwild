extends Node3D
## Prüfbilder des Spiel-Duos in allen Animationen: godot ... duo_shots.tscn -- <ordner> [gesicht] [Animation ...]
## Je Animation ein Bild mit drei Ansichten (vorn schräg, Seite, hinten schräg) zu einem festen Zeitpunkt (zeit=0.45).
## Mit "gesicht" gehen die drei Ansichten nah an Marlos Kopf, mit "weit" weiter weg (für den Flug mit der großen Odette über ihm).

const VIEWS: Array[Vector3] = [Vector3(1.6, 1.5, -5.4), Vector3(5.6, 1.4, 0.2), Vector3(-2.2, 2.2, 5.0)]
const FACE: Array[Vector3] = [Vector3(0.3, 2.0, -2.6), Vector3(1.9, 2.0, -1.7), Vector3(-1.9, 2.0, -1.7)]


func _ready() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0] if args.size() > 0 else "user://"
	var world: WorldEnvironment = WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color(0.62, 0.80, 0.94)
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(0.85, 0.85, 0.95)
	world.environment.ambient_light_energy = 0.7
	add_child(world)
	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-40.0, 150.0, 0.0)
	sun.shadow_enabled = true
	add_child(sun)
	var duo: Node3D = (load("res://scenes/characters/helden_spiel.tscn") as PackedScene).instantiate() as Node3D
	add_child(duo)
	var cam: Camera3D = Camera3D.new()
	cam.fov = 34.0
	add_child(cam)
	var player: AnimationPlayer = duo.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	var close: bool = "gesicht" in args
	var wide: bool = "weit" in args
	var at: float = 0.45                                # Zeitpunkt in der Animation (0..1); "zeit=0.1" stellt ihn um
	var names: PackedStringArray = []
	for a: String in args.slice(1):
		if a.begins_with("zeit="):
			at = a.trim_prefix("zeit=").to_float()
		elif a != "gesicht" and a != "weit":
			names.append(a)
	if names.is_empty():
		names = player.get_animation_list()
	print("Animationen: ", player.get_animation_list())
	for anim: String in names:
		player.play(anim)
		player.seek(player.current_animation_length * at, true)
		player.pause()
		for i: int in VIEWS.size():
			cam.position = FACE[i] if close else (VIEWS[i] * 1.75 + Vector3(0.0, 0.9, 0.0) if wide else VIEWS[i])
			cam.look_at(Vector3(0.0, 1.9 if close else (2.0 if wide else 1.35), 0.0))
			for f: int in 3:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/%s_%d.png" % [out, anim, i])
	get_tree().quit()
