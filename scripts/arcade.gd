extends Control
## "Bolt Blaster" – spielbarer Retro-Automat im Kurbelhain (Hommage an die Automaten-Minispiele der N64-Ära).

signal finished(won: bool)

const W := 640.0
const H := 480.0
const GOAL := 25

var phase := "intro"  # intro, play, win, lose
var px := W * 0.5
var shots: Array = []
var blobs: Array = []
var drops: Array = []
var stars: Array = []
var score := 0
var lives := 3
var time_left := 45.0
var spawn_t := 0.0
var cool := 0.0
var t := 0.0
var inv := 0.0
var font: Font
var parts: Array = []


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	font = load("res://assets/fonts/LilitaOne-Regular.ttf")
	for i in 60:
		stars.append(Vector3(randf() * W, randf() * H, randf_range(20, 80)))


func _process(delta: float) -> void:
	t += delta
	for i in stars.size():
		var st: Vector3 = stars[i]
		st.y = fmod(st.y + st.z * delta, H)
		stars[i] = st
	match phase:
		"intro":
			if Input.is_action_just_pressed("jump") or Input.is_action_just_pressed("attack") or Input.is_action_just_pressed("confirm"):
				phase = "play"
				Audio.sfx("menu_ok")
		"play":
			_play(delta)
		"win", "lose":
			if t > 1.2 and (Input.is_action_just_pressed("jump") or Input.is_action_just_pressed("confirm")):
				finished.emit(phase == "win")
				set_process(false)
	if Input.is_action_just_pressed("pause"):
		finished.emit(false)
		set_process(false)
	for p in parts:
		p.pos += p.vel * delta
		p.life -= delta
	parts = parts.filter(func(p): return p.life > 0.0)
	queue_redraw()


func _play(delta: float) -> void:
	time_left -= delta
	inv = maxf(0.0, inv - delta)
	var ax := Input.get_axis("left", "right")
	px = clampf(px + ax * 330.0 * delta, 24.0, W - 24.0)
	cool -= delta
	if (Input.is_action_pressed("jump") or Input.is_action_pressed("attack") or Input.is_action_pressed("shoot")) and cool <= 0.0:
		cool = 0.22
		shots.append(Vector2(px, H - 60))
		Audio.sfx("arcade_shot")
	for i in shots.size():
		shots[i] = shots[i] - Vector2(0, 520.0 * delta)
	shots = shots.filter(func(s): return s.y > -10.0)
	spawn_t -= delta
	if spawn_t <= 0.0:
		spawn_t = maxf(0.45, 1.1 - (45.0 - time_left) * 0.015)
		blobs.append({"pos": Vector2(randf_range(40, W - 40), -20), "ph": randf() * TAU, "sp": randf_range(60, 110), "drop": randf_range(0.8, 2.5)})
	for b in blobs:
		b.pos.y += b.sp * delta
		b.pos.x += sin(t * 2.0 + b.ph) * 70.0 * delta
		b.drop -= delta
		if b.drop <= 0.0:
			b.drop = randf_range(1.5, 3.0)
			drops.append(b.pos + Vector2(0, 14))
	for i in drops.size():
		drops[i] = drops[i] + Vector2(0, 200.0 * delta)
	# Treffer
	var keep: Array = []
	for b in blobs:
		var dead := false
		for i in shots.size():
			if (shots[i] as Vector2).distance_to(b.pos) < 22.0:
				dead = true
				shots[i] = Vector2(-100, -100)
				break
		if dead:
			score += 1
			Audio.sfx("arcade_boom", 1.0 + randf() * 0.3, -4.0)
			for k in 10:
				parts.append({"pos": b.pos, "vel": Vector2.from_angle(randf() * TAU) * randf_range(40, 160), "life": 0.5})
		elif b.pos.y > H + 20:
			pass
		else:
			keep.append(b)
			if inv <= 0.0 and b.pos.distance_to(Vector2(px, H - 40)) < 28.0:
				_hit()
	blobs = keep
	var dk: Array = []
	for d in drops:
		if inv <= 0.0 and d.distance_to(Vector2(px, H - 40)) < 18.0:
			_hit()
		elif d.y < H + 10:
			dk.append(d)
	drops = dk
	if score >= GOAL:
		phase = "win"
		t = 0.0
		Audio.jingle("jingle_win")
	elif lives <= 0 or time_left <= 0.0:
		phase = "lose"
		t = 0.0
		Audio.jingle("jingle_gameover")


func _hit() -> void:
	lives -= 1
	inv = 1.5
	Audio.sfx("hurt", 1.3)
	for k in 14:
		parts.append({"pos": Vector2(px, H - 40), "vel": Vector2.from_angle(randf() * TAU) * randf_range(40, 200), "life": 0.6})


func _draw() -> void:
	var vs := get_viewport_rect().size
	draw_rect(Rect2(Vector2.ZERO, vs), Color(0.05, 0.03, 0.1, 0.92))
	var sc := minf((vs.x - 80) / W, (vs.y - 80) / H)
	var off := (vs - Vector2(W, H) * sc) * 0.5
	# Gehäuse-Rahmen
	draw_rect(Rect2(off - Vector2(24, 24), Vector2(W, H) * sc + Vector2(48, 48)), Color(0.3, 0.25, 0.75))
	draw_rect(Rect2(off - Vector2(10, 10), Vector2(W, H) * sc + Vector2(20, 20)), Color(0.1, 0.08, 0.15))
	draw_set_transform(off, 0.0, Vector2(sc, sc))
	draw_rect(Rect2(0, 0, W, H), Color(0.02, 0.02, 0.06))
	for s in stars:
		draw_rect(Rect2(s.x, s.y, 2, 2), Color(0.6, 0.7, 1.0, 0.6))
	if phase == "intro":
		_c("BOLT BLASTER", Vector2(W * 0.5, 150), 64, Color(0.4, 1.0, 0.8))
		_c("Triff %d Rostkleckse in 45 Sekunden!" % GOAL, Vector2(W * 0.5, 230), 26, Color.WHITE)
		_c("Links/Rechts: bewegen   ·   Springen: feuern", Vector2(W * 0.5, 280), 20, Color(0.8, 0.8, 1))
		if int(t * 2.0) % 2 == 0:
			_c("SPRINGEN zum Start", Vector2(W * 0.5, 360), 30, Color(1, 0.85, 0.3))
	else:
		for s in shots:
			draw_rect(Rect2(s.x - 3, s.y - 10, 6, 14), Color(1, 0.95, 0.4))
		for b in blobs:
			var p: Vector2 = b.pos
			draw_circle(p, 18, Color(0.75, 0.35, 0.15))
			draw_circle(p + Vector2(-6, -4), 6, Color.WHITE)
			draw_circle(p + Vector2(6, -4), 6, Color.WHITE)
			draw_circle(p + Vector2(-5, -3), 3, Color.BLACK)
			draw_circle(p + Vector2(7, -3), 3, Color.BLACK)
			draw_line(p + Vector2(-11, -12), p + Vector2(-2, -8), Color.BLACK, 3)
			draw_line(p + Vector2(11, -12), p + Vector2(2, -8), Color.BLACK, 3)
		for d in drops:
			draw_circle(d, 5, Color(0.9, 0.45, 0.2))
		for p in parts:
			draw_rect(Rect2(p.pos, Vector2(4, 4)), Color(1, 0.7, 0.3, p.life * 2.0))
		if inv <= 0.0 or int(inv * 10.0) % 2 == 0:
			var c := Vector2(px, H - 40)
			draw_circle(c, 16, Color(0.72, 0.45, 0.24))
			draw_circle(c + Vector2(0, -16), 11, Color(0.72, 0.45, 0.24))
			draw_colored_polygon(PackedVector2Array([c + Vector2(-5, -22), c + Vector2(5, -22), c + Vector2(0, -36)]), Color(1, 0.75, 0.1))
			draw_circle(c + Vector2(-4, -18), 4, Color.WHITE)
			draw_circle(c + Vector2(4, -18), 4, Color.WHITE)
			draw_circle(c + Vector2(-4, -19), 2, Color.BLACK)
			draw_circle(c + Vector2(4, -19), 2, Color.BLACK)
			var flap := sin(t * 30.0) * 8.0
			draw_colored_polygon(PackedVector2Array([c + Vector2(-14, 0), c + Vector2(-34, -8 + flap), c + Vector2(-30, 6)]), Color(0.8, 0.82, 0.9))
			draw_colored_polygon(PackedVector2Array([c + Vector2(14, 0), c + Vector2(34, -8 + flap), c + Vector2(30, 6)]), Color(0.8, 0.82, 0.9))
		_l("PUNKTE %02d/%d" % [score, GOAL], Vector2(14, 30), 24, Color(0.4, 1, 0.8))
		_l("ZEIT %02d" % int(maxf(0.0, time_left)), Vector2(W - 120, 30), 24, Color(1, 0.85, 0.3))
		for i in lives:
			draw_circle(Vector2(W * 0.5 - 30 + i * 30, 22), 9, Color(0.72, 0.45, 0.24))
		if phase == "win":
			_c("GEWONNEN!", Vector2(W * 0.5, 200), 72, Color(1, 0.85, 0.3))
			_c("Ein goldenes Zahnrad springt aus dem Automaten!", Vector2(W * 0.5, 260), 22, Color.WHITE)
		elif phase == "lose":
			_c("GAME OVER", Vector2(W * 0.5, 200), 72, Color(1, 0.4, 0.35))
			_c("Versuch's nochmal!", Vector2(W * 0.5, 260), 24, Color.WHITE)
	# Scanlines
	for y in range(0, int(H), 4):
		draw_rect(Rect2(0, y, W, 1), Color(0, 0, 0, 0.18))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	draw_string(font, Vector2(0, vs.y - 18), "ESC: Automat verlassen", HORIZONTAL_ALIGNMENT_CENTER, vs.x, 22, Color(1, 1, 1, 0.7))


func _c(s: String, p: Vector2, size: int, col: Color) -> void:
	draw_string_outline(font, p - Vector2(W * 0.5, 0) + Vector2(0, 0), s, HORIZONTAL_ALIGNMENT_CENTER, W, size, 8, Color(0, 0, 0))
	draw_string(font, p - Vector2(W * 0.5, 0), s, HORIZONTAL_ALIGNMENT_CENTER, W, size, col)


func _l(s: String, p: Vector2, size: int, col: Color) -> void:
	draw_string(font, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col)
