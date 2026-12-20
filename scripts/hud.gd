extends Control
## HUD im Stil der N64-Klassiker: Zähler fahren bei Änderungen herein und verschwinden wieder.

var show_t := {"hp": 0.0, "gear": 0.0, "screw": 0.0, "robot": 0.0, "nut": 0.0}
var slide := {"hp": 0.0, "gear": 0.0, "screw": 0.0, "robot": 0.0, "nut": 0.0}
var force_all := false
var timer := -1.0
var prompt := ""
var t := 0.0
var font: Font
var bump := {}


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	font = load("res://assets/fonts/LilitaOne-Regular.ttf")
	Game.changed.connect(func(k):
		if k == "hp":
			pop("hp")
		elif k == "nut":
			pop("nut"))


func pop(kind: String, dur := 3.5) -> void:
	if show_t.has(kind):
		show_t[kind] = dur
		bump[kind] = 1.0


func pop_all(dur := 3.0) -> void:
	for k in show_t:
		show_t[k] = dur


func _process(delta: float) -> void:
	t += delta
	for k in show_t:
		show_t[k] = maxf(0.0, show_t[k] - delta)
		var vis: bool = show_t[k] > 0.0 or force_all or (k == "hp" and Game.hp <= 1)
		if k == "nut" and not Game.knows("shoot"):
			vis = false
		if k == "robot" and Game.WORLDS.get(Game.current_world, {}).get("robots", 0) == 0 and not force_all:
			vis = false
		slide[k] = move_toward(slide[k], 1.0 if vis else 0.0, delta * 5.0)
		if bump.has(k):
			bump[k] = maxf(0.0, bump[k] - delta * 3.0)
	queue_redraw()


func _ease(x: float) -> float:
	return 1.0 - pow(1.0 - x, 3.0)


func _txt(pos: Vector2, s: String, size: int, col := Color.WHITE, align := HORIZONTAL_ALIGNMENT_LEFT, w := -1.0) -> void:
	draw_string_outline(font, pos, s, align, w, size, 10, Color(0.12, 0.06, 0.02))
	draw_string(font, pos, s, align, w, size, col)


func cog_poly(c: Vector2, r: float, teeth := 8, rot := 0.0) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in teeth:
		var a0 := TAU * i / teeth + rot
		var st := TAU / teeth
		for k in 4:
			var a: float = a0 + st * [0.0, 0.2, 0.45, 0.65][k]
			var rr: float = r if k in [1, 2] else r * 0.76
			pts.append(c + Vector2(cos(a), sin(a)) * rr)
	return pts


func draw_cog(c: Vector2, r: float, col: Color, rot := 0.0, eyes := false) -> void:
	draw_colored_polygon(cog_poly(c, r + 3, 8, rot), Color(0.15, 0.08, 0.02))
	draw_colored_polygon(cog_poly(c, r, 8, rot), col)
	draw_circle(c, r * 0.32, col.darkened(0.35))
	if eyes:
		for s in [-1, 1]:
			draw_circle(c + Vector2(s * r * 0.3, -r * 0.1), r * 0.22, Color.WHITE)
			draw_circle(c + Vector2(s * r * 0.3 + 1.5, -r * 0.05), r * 0.11, Color.BLACK)


func draw_screw(c: Vector2, r: float, col: Color) -> void:
	draw_circle(c, r + 3, Color(0.15, 0.08, 0.02))
	draw_circle(c, r, col)
	draw_circle(c + Vector2(-r * 0.3, -r * 0.3), r * 0.3, col.lightened(0.4))
	draw_rect(Rect2(c - Vector2(r * 0.7, r * 0.13), Vector2(r * 1.4, r * 0.26)), col.darkened(0.5))
	draw_rect(Rect2(c - Vector2(r * 0.13, r * 0.7), Vector2(r * 0.26, r * 1.4)), col.darkened(0.5))


func draw_robot(c: Vector2, r: float) -> void:
	draw_rect(Rect2(c - Vector2(r * 0.8, r * 0.9) - Vector2(3, 3), Vector2(r * 1.6, r * 1.1) + Vector2(6, 6)), Color(0.15, 0.08, 0.02))
	draw_rect(Rect2(c - Vector2(r * 0.8, r * 0.9), Vector2(r * 1.6, r * 1.1)), Color(0.95, 0.4, 0.35))
	draw_circle(c + Vector2(-r * 0.35, -r * 0.35), r * 0.18, Color(0.6, 1, 1))
	draw_circle(c + Vector2(r * 0.35, -r * 0.35), r * 0.18, Color(0.6, 1, 1))
	draw_rect(Rect2(c + Vector2(-r * 0.6, r * 0.25), Vector2(r * 1.2, r * 0.7)), Color(0.85, 0.3, 0.3))
	draw_line(c + Vector2(0, -r * 0.9), c + Vector2(0, -r * 1.3), Color.BLACK, 3)
	draw_circle(c + Vector2(0, -r * 1.35), r * 0.15, Color(1, 0.3, 0.3))


func draw_nut(c: Vector2, r: float) -> void:
	var pts := PackedVector2Array()
	for i in 6:
		pts.append(c + Vector2(cos(TAU * i / 6.0), sin(TAU * i / 6.0)) * r)
	var outl := PackedVector2Array()
	for i in 6:
		outl.append(c + Vector2(cos(TAU * i / 6.0), sin(TAU * i / 6.0)) * (r + 3))
	draw_colored_polygon(outl, Color(0.15, 0.08, 0.02))
	draw_colored_polygon(pts, Color(0.78, 0.8, 0.85))
	draw_circle(c, r * 0.4, Color(0.2, 0.2, 0.25))


func _draw() -> void:
	var vs := get_viewport_rect().size
	# ---- Energie (Zahnrad-Segmente) oben links
	var a: float = _ease(slide.hp)
	if a > 0.01:
		var x0 := -260.0 + a * 290.0
		var mx: int = Game.state.max_hp
		for i in mx:
			var full := i < Game.hp
			var c := Vector2(x0 + i * 46.0, 48.0)
			var wob := sin(t * 6.0 + i) * 0.1 if Game.hp <= 1 and full else 0.0
			draw_cog(c, 19.0 * (1.0 + bump.get("hp", 0.0) * 0.2 * (1 if i == Game.hp - 1 else 0)), Color(1.0, 0.78, 0.2) if full else Color(0.35, 0.3, 0.3, 0.8), t * 0.3 + wob)
	# ---- Zähler rechts
	var rows := [["gear", 0], ["screw", 1], ["robot", 2], ["nut", 3]]
	for r in rows:
		var k: String = r[0]
		var s: float = _ease(slide[k])
		if s < 0.01:
			continue
		var y: float = 52.0 + r[1] * 62.0
		var x := vs.x + 40.0 - s * 260.0
		var sc: float = 1.0 + bump.get(k, 0.0) * 0.35
		match k:
			"gear":
				draw_cog(Vector2(x + 30, y - 10), 22.0 * sc, Color(1.0, 0.8, 0.2), t * 1.5, true)
				_txt(Vector2(x + 64, y + 6), "× %d" % Game.gears(), int(38 * sc))
			"screw":
				var ch := Game.cur_char()
				var w := Game.current_world
				var tot: int = Game.WORLDS.get(w, {}).get("screws", {}).get(ch, 0)
				draw_screw(Vector2(x + 30, y - 10), 17.0 * sc, Game.char_color())
				_txt(Vector2(x + 64, y + 6), "%d/%d" % [Game.count("screw", w, ch), tot] if tot > 0 else "%d" % Game.count("screw", "", ch), int(36 * sc))
			"robot":
				var need: int = Game.WORLDS.get(Game.current_world, {}).get("robots", 0)
				draw_robot(Vector2(x + 30, y - 6), 17.0 * sc)
				_txt(Vector2(x + 64, y + 6), "%d/%d" % [Game.count("robot", Game.current_world), need], int(36 * sc))
			"nut":
				draw_nut(Vector2(x + 30, y - 10), 15.0 * sc)
				_txt(Vector2(x + 64, y + 6), "× %d" % Game.state.nuts, int(36 * sc))
	# ---- Minispiel-Timer
	if timer >= 0.0:
		var col := Color(1, 1, 1) if timer > 5.0 else Color(1, 0.4, 0.3)
		_txt(Vector2(vs.x * 0.5 - 100, 70), "%02d" % int(ceil(timer)), 64, col, HORIZONTAL_ALIGNMENT_CENTER, 200)
	# ---- Interaktions-Hinweis
	if prompt != "":
		var pw := 360.0
		var pr := Rect2(vs.x * 0.5 - pw * 0.5, vs.y - 92, pw, 50)
		draw_rect(pr.grow(3), Color(0.15, 0.08, 0.02, 0.85))
		draw_rect(pr, Color(1.0, 0.92, 0.6, 0.92))
		draw_string(font, Vector2(pr.position.x, pr.position.y + 35), prompt, HORIZONTAL_ALIGNMENT_CENTER, pw, 28, Color(0.25, 0.12, 0.05))
