extends Node
## Spielablauf: Titelbild, Weltwechsel, Dialoge mit Porträt & Brabbelstimme, HUD, Pause, Spielautomat.

const WORLD_SCRIPTS := {
	"hub": "res://scripts/worlds/hub.gd",
	"level1": "res://scripts/worlds/level1.gd",
}
const NAMES := {"rusty": "Rusty", "pip": "Pip", "bruno": "Bruno", "kurbel": "Opa Kurbel", "baronin": "Baronin von Rost",
	"muschel": "Bürgermeister Muschel", "robot": "Aufzieh-Roboter"}
const NAME_COL := {"rusty": Color(1, 0.85, 0.4), "pip": Color(1, 0.65, 0.35), "bruno": Color(0.5, 0.75, 1), "kurbel": Color(0.6, 0.95, 0.5),
	"baronin": Color(0.85, 0.55, 1.0), "muschel": Color(1, 0.55, 0.5), "robot": Color(0.6, 1, 1)}

var world: Node3D
var world_root: Node3D
var player: CharacterBody3D
var cam: Node3D
var ui: CanvasLayer
var hud: Control
var fade_rect: ColorRect
var toast: Label
var dlg_panel: Control
var dlg_name: Label
var dlg_text: Label
var dlg_more: Label
var portrait_vp: SubViewport
var portrait_holder: Node3D
var portrait_model: Node3D
var title_ui: Control
var pause_ui: Control
var arcade: Control
var lines: Array = []
var line_i := 0
var dlg_done: Callable
var typing := 0.0
var in_dialogue := false
var fading := false
var in_title := true
var title_t := 0.0
var _voice_t := 0.0
var _confirm_lock := 0.0
var font: Font


func _ready() -> void:
	Game.main = self
	process_mode = Node.PROCESS_MODE_ALWAYS
	font = load("res://assets/fonts/LilitaOne-Regular.ttf")
	world_root = Node3D.new()
	world_root.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(world_root)
	_build_ui()
	show_title()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--test=") and ResourceLoader.exists("res://tools/%s.gd" % a.substr(7)):
			add_child(load("res://tools/%s.gd" % a.substr(7)).new())


func input_blocked() -> bool:
	return in_dialogue or fading or in_title or get_tree().paused


# ================================================================== UI-Aufbau

func _place(c: Control, anchor: Vector2, pos: Vector2, size: Vector2) -> void:
	c.anchor_left = anchor.x
	c.anchor_right = anchor.x
	c.anchor_top = anchor.y
	c.anchor_bottom = anchor.y
	c.offset_left = pos.x
	c.offset_top = pos.y
	c.offset_right = pos.x + size.x
	c.offset_bottom = pos.y + size.y


func _label(parent: Node, size: int, col := Color.WHITE, outline := 12) -> Label:
	var l := Label.new()
	l.add_theme_font_override("font", font)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_outline_color", Color(0.12, 0.06, 0.02))
	l.add_theme_constant_override("outline_size", outline)
	parent.add_child(l)
	return l


func _build_ui() -> void:
	ui = CanvasLayer.new()
	ui.layer = 10
	add_child(ui)
	hud = preload("res://scripts/hud.gd").new()
	ui.add_child(hud)
	toast = _label(ui, 46, Color(1, 0.92, 0.45), 14)
	toast.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_place(toast, Vector2(0.5, 0), Vector2(-600, 120), Vector2(1200, 60))
	toast.pivot_offset = Vector2(600, 30)
	toast.modulate.a = 0.0
	# Dialogbox
	dlg_panel = Control.new()
	dlg_panel.set_anchors_preset(Control.PRESET_FULL_RECT)
	dlg_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dlg_panel.visible = false
	ui.add_child(dlg_panel)
	var box := Panel.new()
	_place(box, Vector2(0.5, 1), Vector2(-470, -230), Vector2(940, 200))
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.13, 0.1, 0.22, 0.92)
	sb.border_color = Color(1, 0.8, 0.3)
	sb.set_border_width_all(5)
	sb.set_corner_radius_all(26)
	sb.shadow_size = 8
	sb.shadow_color = Color(0, 0, 0, 0.35)
	box.add_theme_stylebox_override("panel", sb)
	dlg_panel.add_child(box)
	# Porträt per SubViewport mit eigener 3D-Welt
	var svc := SubViewportContainer.new()
	svc.position = Vector2(14, 14)
	svc.size = Vector2(172, 172)
	svc.stretch = true
	box.add_child(svc)
	portrait_vp = SubViewport.new()
	portrait_vp.size = Vector2i(172, 172)
	portrait_vp.own_world_3d = true
	portrait_vp.transparent_bg = true
	portrait_vp.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
	svc.add_child(portrait_vp)
	var pc := Camera3D.new()
	pc.position = Vector3(0, 1.55, -3.0)
	pc.fov = 34
	portrait_vp.add_child(pc)
	pc.look_at(Vector3(0, 1.35, 0), Vector3.UP)
	var pl := DirectionalLight3D.new()
	pl.rotation_degrees = Vector3(-35, 160, 0)
	pl.light_energy = 1.2
	portrait_vp.add_child(pl)
	var pe := WorldEnvironment.new()
	var pen := Environment.new()
	pen.background_mode = Environment.BG_CLEAR_COLOR
	pen.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	pen.ambient_light_color = Color(0.85, 0.85, 0.95)
	pen.ambient_light_energy = 0.8
	pe.environment = pen
	portrait_vp.add_child(pe)
	portrait_holder = Node3D.new()
	portrait_vp.add_child(portrait_holder)
	dlg_name = _label(box, 34, Color(1, 0.85, 0.4), 10)
	dlg_name.position = Vector2(200, 12)
	dlg_text = _label(box, 30, Color(1, 1, 1), 6)
	dlg_text.position = Vector2(200, 56)
	dlg_text.size = Vector2(715, 130)
	dlg_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	dlg_more = _label(box, 30, Color(1, 0.85, 0.3), 8)
	dlg_more.text = "▼"
	dlg_more.position = Vector2(890, 150)
	# Überblendung
	fade_rect = ColorRect.new()
	fade_rect.color = Color(0, 0, 0, 0)
	fade_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	fade_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ui.add_child(fade_rect)


# ================================================================== Titelbild

func show_title() -> void:
	in_title = true
	get_tree().paused = false
	_clear_world()
	world = load(WORLD_SCRIPTS["hub"]).new()
	world.title_mode = true
	world_root.add_child(world)
	world.build()
	var c := Camera3D.new()
	c.name = "TitleCam"
	c.fov = 60
	world_root.add_child(c)
	c.current = true
	Audio.music("music_hub")
	if title_ui:
		title_ui.queue_free()
	title_ui = Control.new()
	title_ui.set_anchors_preset(Control.PRESET_FULL_RECT)
	ui.add_child(title_ui)
	ui.move_child(title_ui, 0)
	var logo := _label(title_ui, 150, Color(1, 0.82, 0.22), 30)
	logo.text = "COGWILD"
	logo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_place(logo, Vector2(0.5, 0), Vector2(-500, 40), Vector2(1000, 180))
	logo.name = "Logo"
	var sub := _label(title_ui, 48, Color(1, 1, 1), 14)
	sub.text = "Rusty & Pip"
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_place(sub, Vector2(0.5, 0), Vector2(-400, 215), Vector2(800, 60))
	var vb := VBoxContainer.new()
	_place(vb, Vector2(0.5, 1), Vector2(-190, -290), Vector2(380, 240))
	vb.add_theme_constant_override("separation", 12)
	title_ui.add_child(vb)
	var first: Button = null
	if Game.has_save():
		first = _button(vb, "Weiterspielen", func(): start_game(false))
		_button(vb, "Neues Spiel", func(): start_game(true))
	else:
		first = _button(vb, "Spiel starten", func(): start_game(true))
	_button(vb, "Steuerung", func(): _controls_popup(title_ui))
	first.call_deferred("grab_focus")
	var hint := _label(title_ui, 22, Color(1, 1, 1, 0.85), 6)
	hint.text = "Ein Fan-Projekt im Geiste der N64-Collect-a-thons · eigene Figuren, Musik & Welt"
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_place(hint, Vector2(0.5, 1), Vector2(-600, -44), Vector2(1200, 30))
	# Rusty & Pip winken im Titelbild
	var r := CharModels.rusty()
	r.name = "TitleRusty"
	world_root.add_child(r)
	r.position = Vector3(2, world.h(2, 18), 18)
	r.rotation.y = 0.0


func _button(parent: Node, text: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(380, 64)
	b.add_theme_font_override("font", font)
	b.add_theme_font_size_override("font_size", 34)
	var n := StyleBoxFlat.new()
	n.bg_color = Color(0.85, 0.35, 0.15)
	n.border_color = Color(0.3, 0.12, 0.04)
	n.set_border_width_all(4)
	n.set_corner_radius_all(20)
	var hv := n.duplicate()
	hv.bg_color = Color(1.0, 0.72, 0.2)
	b.add_theme_stylebox_override("normal", n)
	b.add_theme_stylebox_override("hover", hv)
	b.add_theme_stylebox_override("focus", hv)
	b.add_theme_stylebox_override("pressed", hv)
	b.add_theme_color_override("font_color", Color.WHITE)
	b.add_theme_color_override("font_focus_color", Color(0.3, 0.1, 0.0))
	b.add_theme_color_override("font_hover_color", Color(0.3, 0.1, 0.0))
	b.add_theme_color_override("font_outline_color", Color(0.2, 0.08, 0.02))
	b.add_theme_constant_override("outline_size", 6)
	b.pressed.connect(func():
		Audio.sfx("menu_ok")
		cb.call())
	b.focus_entered.connect(func(): Audio.sfx("menu_move"))
	b.process_mode = Node.PROCESS_MODE_ALWAYS
	parent.add_child(b)
	return b


func _controls_popup(parent: Control) -> void:
	var p := Panel.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.13, 0.1, 0.22, 0.96)
	sb.border_color = Color(1, 0.8, 0.3)
	sb.set_border_width_all(5)
	sb.set_corner_radius_all(24)
	p.add_theme_stylebox_override("panel", sb)
	_place(p, Vector2(0.5, 0.5), Vector2(-430, -300), Vector2(860, 600))
	p.process_mode = Node.PROCESS_MODE_ALWAYS
	parent.add_child(p)
	var l := _label(p, 25, Color.WHITE, 4)
	l.position = Vector2(36, 26)
	l.size = Vector2(800, 480)
	l.text = """STEUERUNG  (Tastatur  ·  Gamepad)

Laufen: WASD / Pfeiltasten  ·  linker Stick
Springen: LEERTASTE  ·  A      (gedrückt halten = höher)
Krallenhieb / Rolle (beim Rennen): J oder Linksklick  ·  X
In der Luft angreifen = Picken
Ducken: SHIFT  ·  Schultertaste hinten
Muttern spucken: K oder Rechtsklick  ·  Y
Reden / Benutzen: F oder ENTER  ·  B
Kamera drehen: Q / E, Maus (ins Bild klicken)  ·  rechter Stick
Pause & Übersicht: ESC  ·  Start

Neue Moves bringt dir Opa Kurbel bei!"""
	var b := _button(p, "OK", func(): p.queue_free())
	b.position = Vector2(240, 510)
	b.call_deferred("grab_focus")


func start_game(new_game: bool) -> void:
	if new_game:
		Game.wipe()
	Game.state.started = true
	in_title = false
	if title_ui:
		title_ui.queue_free()
		title_ui = null
	go_world(Game.current_world if not new_game else "hub", "start" if new_game else "last")


# ================================================================== Welten

func _clear_world() -> void:
	for c in world_root.get_children():
		c.queue_free()
	world = null
	player = null
	cam = null


func fade(mid: Callable, dur := 0.35) -> void:
	fading = true
	var tw := create_tween()
	tw.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tw.tween_property(fade_rect, "color:a", 1.0, dur)
	tw.tween_callback(mid)
	tw.tween_interval(0.12)
	tw.tween_property(fade_rect, "color:a", 0.0, dur)
	tw.tween_callback(func(): fading = false)


func go_world(id: String, spawn := "start") -> void:
	if fading:
		return
	Audio.sfx("warp")
	fade(func(): _load_world(id, spawn), 0.45)


func _load_world(id: String, spawn: String) -> void:
	_clear_world()
	Game.current_world = id
	world = load(WORLD_SCRIPTS[id]).new()
	world_root.add_child(world)
	world.build()
	player = preload("res://scripts/player.gd").new()
	world_root.add_child(player)
	player.world = world
	world.player = player
	cam = preload("res://scripts/camera_rig.gd").new()
	world_root.add_child(cam)
	cam.target = player
	player.cam = cam
	cam.exclude(player)
	var sp: Array = world.spawns.get(spawn, world.spawns.get("start"))
	if spawn == "last" and Game.state.flags.has("last_pos_" + id):
		var lp: Array = Game.state.flags["last_pos_" + id]
		sp = [Vector3(lp[0], lp[1], lp[2]), lp[3]]
	player.teleport(sp[0], sp[1])
	cam.snap(sp[1])
	Game.hp = Game.state.max_hp
	Audio.music(world.music, world.music_var)
	hud.pop_all(3.0)
	Game.save_game()
	world.on_enter()


func player_died() -> void:
	player.set_locked(true)
	Audio.jingle("jingle_gameover")
	hud_toast("Autsch! Nochmal von vorn …", 2.5)
	get_tree().create_timer(2.2).timeout.connect(func():
		Game.hp = Game.state.max_hp
		go_world(Game.current_world, "start"))


# ================================================================== HUD-Schnittstelle

func hud_show(kind: String) -> void:
	hud.pop(kind)


func hud_toast(text: String, dur := 2.0) -> void:
	toast.text = text
	var tw := create_tween()
	tw.tween_property(toast, "modulate:a", 1.0, 0.15)
	tw.parallel().tween_property(toast, "scale", Vector2.ONE, 0.15).from(Vector2(0.7, 0.7))
	tw.tween_interval(dur)
	tw.tween_property(toast, "modulate:a", 0.0, 0.4)


func hud_timer(t: float) -> void:
	hud.timer = t


# ================================================================== Dialoge

func dialogue(ls: Array, done := Callable()) -> void:
	if ls.is_empty():
		if done.is_valid():
			done.call()
		return
	lines = ls
	line_i = 0
	dlg_done = done
	in_dialogue = true
	dlg_panel.visible = true
	Audio.sfx("text_open")
	if player:
		player.velocity = Vector3.ZERO
	_show_line()
	_confirm_lock = 0.25


func _show_line() -> void:
	var who: String = lines[line_i][0]
	dlg_name.text = NAMES.get(who, who)
	dlg_name.add_theme_color_override("font_color", NAME_COL.get(who, Color.WHITE))
	dlg_text.text = lines[line_i][1]
	dlg_text.visible_characters = 0
	typing = 0.0
	for c in portrait_holder.get_children():
		c.queue_free()
	portrait_model = CharModels.build(who)
	portrait_holder.add_child(portrait_model)
	portrait_holder.rotation.y = 0.35
	if who == "pip":
		portrait_holder.position = Vector3(0, 0.2, 0)
	elif who == "kurbel":
		portrait_holder.position = Vector3(0, 0.25, 0.6)
	elif who == "muschel" or who == "robot":
		portrait_holder.position = Vector3(0, 0.4, 0)
	elif who == "bruno":
		portrait_holder.position = Vector3(0, -0.3, 0)
	else:
		portrait_holder.position = Vector3(0, 0, 0)


func _line_done() -> bool:
	return int(typing) >= dlg_text.text.length()


func _advance() -> void:
	if not _line_done():
		typing = float(dlg_text.text.length())
		dlg_text.visible_characters = -1
		return
	line_i += 1
	Audio.sfx("menu_move", 1.2, -6.0)
	if line_i >= lines.size():
		in_dialogue = false
		dlg_panel.visible = false
		var cb := dlg_done
		dlg_done = Callable()
		if cb.is_valid():
			cb.call()
		return
	_show_line()


# ================================================================== Pause

func toggle_pause() -> void:
	if in_title or in_dialogue or arcade or fading:
		return
	if get_tree().paused:
		get_tree().paused = false
		if pause_ui:
			pause_ui.queue_free()
			pause_ui = null
		hud.force_all = false
		Audio.sfx("pause")
		return
	get_tree().paused = true
	Audio.sfx("pause")
	hud.force_all = true
	if player:
		Game.state.flags["last_pos_" + Game.current_world] = [player.global_position.x, player.global_position.y + 0.2, player.global_position.z, player.facing]
	Game.save_game()
	pause_ui = Control.new()
	pause_ui.set_anchors_preset(Control.PRESET_FULL_RECT)
	pause_ui.process_mode = Node.PROCESS_MODE_ALWAYS
	ui.add_child(pause_ui)
	ui.move_child(pause_ui, hud.get_index() + 1)
	var dim := ColorRect.new()
	dim.color = Color(0.05, 0.03, 0.12, 0.55)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	pause_ui.add_child(dim)
	var p := Panel.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.13, 0.1, 0.22, 0.95)
	sb.border_color = Color(1, 0.8, 0.3)
	sb.set_border_width_all(5)
	sb.set_corner_radius_all(26)
	p.add_theme_stylebox_override("panel", sb)
	_place(p, Vector2(0.5, 0.5), Vector2(-470, -300), Vector2(940, 600))
	pause_ui.add_child(p)
	var title := _label(p, 52, Color(1, 0.82, 0.25), 14)
	title.text = "PAUSE – " + Game.WORLDS[Game.current_world].name
	title.position = Vector2(30, 14)
	var info := _label(p, 24, Color.WHITE, 4)
	info.position = Vector2(36, 90)
	info.size = Vector2(520, 380)
	var txt := ""
	for w in Game.WORLDS:
		var d: Dictionary = Game.WORLDS[w]
		txt += "%s\n   Zahnräder %d/%d" % [d.name, Game.count("gear", w), d.gears]
		for ch in d.screws:
			txt += "   ·   %s-Schrauben %d/%d" % [Game.CHARS[ch].short, Game.count("screw", w, ch), d.screws[ch]]
		if d.robots > 0:
			txt += "\n   Roboter %d/%d" % [Game.count("robot", w), d.robots]
		txt += "\n"
	txt += "\nGesamt: %d goldene Zahnräder · %d Schrauben" % [Game.gears(), Game.screws_total()]
	var mv := []
	for m in Game.MOVES:
		if Game.knows(m):
			mv.append(Game.MOVES[m][0])
	txt += "\n\nMoves: " + (", ".join(PackedStringArray(mv)) if mv.size() > 0 else "Springen, Krallenhieb, Rolle, Picken")
	txt += "\nFamilie: " + ", ".join(PackedStringArray(Game.state.unlocked_chars.keys().map(func(c): return Game.CHARS[c].name)))
	info.text = txt
	info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var vb := VBoxContainer.new()
	vb.position = Vector2(590, 100)
	vb.size = Vector2(320, 460)
	vb.add_theme_constant_override("separation", 10)
	p.add_child(vb)
	var b1 := _button(vb, "Weiter", toggle_pause)
	b1.custom_minimum_size = Vector2(320, 58)
	if Game.current_world != "hub":
		var bh := _button(vb, "Zum Kurbelhain", func():
			toggle_pause()
			go_world("hub", "from_level1"))
		bh.custom_minimum_size = Vector2(320, 58)
	var bm := _button(vb, "Musik: %d%%" % int(Game.music_vol * 100), Callable())
	bm.custom_minimum_size = Vector2(320, 58)
	bm.pressed.connect(func():
		Game.music_vol = 0.0 if Game.music_vol >= 1.0 else minf(1.0, Game.music_vol + 0.2)
		bm.text = "Musik: %d%%" % int(Game.music_vol * 100))
	var bc := _button(vb, "Steuerung", func(): _controls_popup(pause_ui))
	bc.custom_minimum_size = Vector2(320, 58)
	var bt := _button(vb, "Titelbild", func():
		toggle_pause()
		Game.save_game()
		fade(show_title))
	bt.custom_minimum_size = Vector2(320, 58)
	b1.call_deferred("grab_focus")


# ================================================================== Spielautomat

func start_arcade() -> void:
	if arcade:
		return
	get_tree().paused = true
	arcade = preload("res://scripts/arcade.gd").new()
	arcade.process_mode = Node.PROCESS_MODE_ALWAYS
	ui.add_child(arcade)
	arcade.finished.connect(_arcade_done)
	Audio.music("music_arcade")


func _arcade_done(won: bool) -> void:
	arcade.queue_free()
	arcade = null
	get_tree().paused = false
	Audio.music(world.music, world.music_var)
	if won and world.has_method("on_arcade_won"):
		world.on_arcade_won()


# ================================================================== Schleife

func _process(delta: float) -> void:
	_confirm_lock = maxf(0.0, _confirm_lock - delta)
	if in_title and world:
		title_t += delta
		var c: Camera3D = world_root.get_node_or_null("TitleCam")
		if c:
			var a := title_t * 0.05
			c.position = Vector3(sin(a) * 34.0, 16.0 + sin(title_t * 0.2) * 2.0, cos(a) * 34.0 + 6.0)
			c.look_at(Vector3(0, 6, 6), Vector3.UP)
		var tr := world_root.get_node_or_null("TitleRusty") as Node3D
		if tr and c:
			var d := c.global_position - tr.global_position
			tr.rotation.y = atan2(-d.x, -d.z)
			var parts: Dictionary = tr.get_meta("parts")
			parts.arm_r.rotation_degrees.z = 150 + sin(title_t * 8.0) * 25.0
			parts.body.position.y = 0.78 + absf(sin(title_t * 3.0)) * 0.08
			parts.wing_l.rotation_degrees.z = -sin(title_t * 30.0) * 50.0
			parts.wing_r.rotation_degrees.z = sin(title_t * 30.0) * 50.0
			parts.partner.position.y = 0.55
		var logo := title_ui.get_node_or_null("Logo") as Label if title_ui else null
		if logo:
			logo.rotation = sin(title_t * 1.5) * 0.025
			logo.pivot_offset = logo.size * 0.5
			logo.scale = Vector2.ONE * (1.0 + sin(title_t * 3.0) * 0.02)
	if in_dialogue:
		if not _line_done():
			typing += delta * 42.0
			dlg_text.visible_characters = -1 if _line_done() else int(typing)
			_voice_t -= delta
			if _voice_t <= 0.0:
				_voice_t = 0.09
				var who: String = lines[line_i][0]
				Audio.voice(who)
		dlg_more.visible = _line_done() and int(Time.get_ticks_msec() / 300) % 2 == 0
		if portrait_model:
			var pt: Dictionary = portrait_model.get_meta("parts")
			var k := Time.get_ticks_msec() / 1000.0
			if pt.has("head"):
				(pt.head as Node3D).rotation.z = sin(k * 6.0) * 0.08 if not _line_done() else sin(k * 1.5) * 0.04
				(pt.head as Node3D).rotation.x = (sin(k * 18.0) * 0.06) if not _line_done() else 0.0
		if _confirm_lock <= 0.0 and (Input.is_action_just_pressed("confirm") or Input.is_action_just_pressed("attack")):
			_confirm_lock = 0.12
			_advance()
	# Interaktions-Hinweis
	hud.prompt = ""
	if player and not input_blocked():
		var n: Node = player.nearest_interactable()
		if n:
			hud.prompt = "F: " + _prompt_for(n)
	if Input.is_action_just_pressed("pause"):
		toggle_pause()


func _prompt_for(n: Node) -> String:
	var k = n.get("kind")
	if k == null:
		return "Reden"
	match k:
		"tag_barrel": return "Familie tauschen"
		"bonus_barrel": return "Bonus-Fass"
		"dig_pad": return "Buddeln"
		"gear_door": return "Zahnräder einsetzen"
		"cabinet": return "Bolt Blaster spielen"
	return "Benutzen"


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and not in_title and not get_tree().paused and not in_dialogue:
		if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED and event.button_index == MOUSE_BUTTON_LEFT:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	if event.is_action_pressed("pause") and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
