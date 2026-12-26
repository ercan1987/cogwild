extends Node
## Ansichten der Grafikprobe (oder eines anderen Levels) als Bilder:
## godot --path . res://tools/tests/grafik_views.tscn -- <ordner/> [szene.tscn] [ohne_figur] [ohne=Knoten,Knoten] [name:x,y,z:tx,ty,tz[:fov] ...]
## Ohne eigene Ansichten kommen die festen der Grafikprobe; "vorlage" entspricht dem Blick des Konzeptbilds A.

const VIEWS: Dictionary[String, Array] = {
	"vorlage": [Vector3(0.9, 2.7, 20.4), Vector3(1.1, 2.9, 0.0), 58.0], "pfad": [Vector3(3.6, 3.4, 9.5), Vector3(1.0, 2.0, -2.0), 55.0],
	"bucht": [Vector3(4.0, 2.6, 12.5), Vector3(11.0, 0.4, 2.5), 55.0], "klippe": [Vector3(-3.5, 4.0, 3.0), Vector3(-6.0, 6.5, -12.0), 60.0],
	"oben": [Vector3(14.0, 26.0, 30.0), Vector3(0.0, 2.0, -4.0), 50.0], "boot": [Vector3(-4.5, 2.2, 17.0), Vector3(-10.0, 1.0, 11.0), 50.0],
}


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var scene: String = "res://scenes/levels/grafikprobe.tscn"
	var views: Dictionary[String, Array] = {}
	var hide: bool = false
	var without: PackedStringArray = []
	for a: String in args.slice(1):
		if a.ends_with(".tscn"):
			scene = a
		elif a == "ohne_figur":
			hide = true
		elif a.begins_with("ohne="):                         # Knoten ausblenden, um zu messen, was sie kosten: ohne=Bewuchs,Bauten/Modell/Laub
			without.append_array(a.trim_prefix("ohne=").split(","))
		elif a.contains(":"):
			var p: PackedStringArray = a.split(":")
			var at: PackedFloat64Array = p[1].split_floats(",")
			var to: PackedFloat64Array = p[2].split_floats(",")
			views[p[0]] = [Vector3(at[0], at[1], at[2]), Vector3(to[0], to[1], to[2]), float(p[3]) if p.size() > 3 else 55.0]
		elif VIEWS.has(a):
			views[a] = VIEWS[a]
	if views.is_empty():
		views = VIEWS
	var level: Node3D = (load(scene) as PackedScene).instantiate() as Node3D
	add_child(level)
	for n: String in ["Hud", "DebugOverlay", "DialogueBox"] + (["CameraRig", "Player"] if hide else []):
		var c: Node = level.get_node_or_null(n)
		if c:
			c.queue_free()
	for n: String in without:
		var c: Node3D = level.get_node_or_null(n) as Node3D
		if c:
			c.visible = false
		else:
			print("ohne: Knoten fehlt: ", n)
	var cam: Camera3D = Camera3D.new()
	cam.far = 900.0
	add_child(cam)
	await get_tree().create_timer(1.0).timeout
	DirAccess.make_dir_recursive_absolute(args[0])
	for view_name: String in views:
		cam.global_position = views[view_name][0]
		cam.look_at(views[view_name][1])
		cam.fov = views[view_name][2]
		cam.make_current()
		await get_tree().create_timer(0.6).timeout             # Nah/Fern-Umschalter (ZoneLod, InteriorCull) arbeiten im Takt: erst messen, wenn sie umgeschaltet haben
		for i: int in 2:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		print("BILD %s: %d Dreiecke, %d Zeichenaufrufe" % [view_name, Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
			Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])
		get_viewport().get_texture().get_image().save_png(args[0] + view_name + ".png")
	get_tree().quit()
