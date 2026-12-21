extends Node
## Freie Kamera-Ansichten eines Levels (nur lokal, mit Bildausgabe): Pfad und Ansichten per Kommandozeile.
## godot --path . res://tools/tests/kk_views.tscn -- <level.tscn> <ausgabe/> name:x,y,z:tx,ty,tz ...
func _ready() -> void:
	_run.call_deferred()
func _run() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var level: Node3D = (load(args[0]) as PackedScene).instantiate()
	add_child(level)
	for n: String in ["Hud", "DebugOverlay", "DialogueBox"]:
		var c: Node = level.get_node_or_null(n)
		if c: c.queue_free()
	var cam: Camera3D = Camera3D.new()
	cam.far = 400.0; cam.fov = 70.0
	add_child(cam)
	await get_tree().create_timer(1.0).timeout
	DirAccess.make_dir_recursive_absolute(args[1])
	for i in range(2, args.size()):
		var parts: PackedStringArray = args[i].split(":")
		var a: PackedFloat64Array = parts[1].split_floats(",")
		var t: PackedFloat64Array = parts[2].split_floats(",")
		cam.global_position = Vector3(a[0], a[1], a[2])
		cam.look_at(Vector3(t[0], t[1], t[2]))
		cam.make_current()
		await get_tree().process_frame
		await get_tree().process_frame
		await get_tree().process_frame
		print("BUDGET %s: %d Dreiecke, %d Draw Calls" % [parts[0], Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])
		get_viewport().get_texture().get_image().save_png(args[1] + parts[0] + ".png")
	get_tree().quit()
