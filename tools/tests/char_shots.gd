extends Node3D
## Nahaufnahmen von Rusty & Pip in allen Animationen (nur lokal, mit Bildausgabe starten).
var out: String = "/home/claude/shots_p2/"
func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(out)
	_run.call_deferred()
func _run() -> void:
	var env := WorldEnvironment.new(); env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.55, 0.78, 0.95)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.75, 0.75, 0.85); env.environment.ambient_light_energy = 0.6
	add_child(env)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50, -35, 0); add_child(sun)
	var floor_body := StaticBody3D.new(); var cs := CollisionShape3D.new(); var bs := BoxShape3D.new()
	bs.size = Vector3(20, 1, 20); cs.shape = bs; floor_body.add_child(cs); floor_body.position.y = -0.5
	var fm := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = bs.size; fm.mesh = bm; floor_body.add_child(fm)
	add_child(floor_body)
	var p: Player = (load("res://scenes/player/player.tscn") as PackedScene).instantiate() as Player
	add_child(p)
	var cam := Camera3D.new(); cam.fov = 40; add_child(cam)
	await get_tree().create_timer(0.5).timeout
	var ap: AnimationPlayer = p.find_children("*", "AnimationPlayer", true, false)[0]
	var views: Dictionary = {"front": Vector3(1.5, 1.6, -4.2), "side": Vector3(4.4, 1.5, 0.3), "back": Vector3(-1.8, 2.2, 3.8)}
	for anim: String in ["Idle", "Run", "Jump", "Fall", "Flutter", "Salto", "Claw", "Roll", "Peck", "Pound"]:
		ap.play(anim); ap.seek(ap.current_animation_length * 0.45, true); ap.pause()
		for v: String in views:
			if anim != "Idle" and v == "back":
				continue
			cam.position = views[v]; cam.look_at(Vector3(0, 1.0, 0))
			await get_tree().process_frame; await get_tree().process_frame
			get_viewport().get_texture().get_image().save_png(out + "%s_%s.png" % [anim, v])
	get_tree().quit()
