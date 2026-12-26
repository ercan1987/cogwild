extends "res://tools/tests/play_base.gd"
## Touch-Steuerung (nur lokal): simulierte Finger auf dem Bildschirm – Stick, Kamera, Knöpfe, Kombos.

var tc: TouchControls


func _ready() -> void:
	_run.call_deferred()


## Bildschirm-Ereignisse kommen in Fensterkoordinaten; die Steuerung sieht sie in Viewport-Koordinaten.
func _win(v: Vector2) -> Vector2:
	return v * Vector2(DisplayServer.window_get_size()) / get_viewport().get_visible_rect().size


func _touch(i: int, pos: Vector2, down: bool) -> void:
	var ev: InputEventScreenTouch = InputEventScreenTouch.new()
	ev.index = i; ev.position = _win(pos); ev.pressed = down
	Input.parse_input_event(ev)


func _drag(i: int, from: Vector2, to: Vector2, steps: int = 8) -> void:
	for k in steps:
		var a: Vector2 = from.lerp(to, float(k) / steps)
		var b: Vector2 = from.lerp(to, float(k + 1) / steps)
		var ev: InputEventScreenDrag = InputEventScreenDrag.new()
		ev.index = i; ev.position = _win(b); ev.relative = _win(b) - _win(a)
		Input.parse_input_event(ev)
		await get_tree().physics_frame


func _btn(action: StringName) -> TouchButton:
	for b: TouchButton in tc.buttons:
		if b.action == action: return b
	return null


func _run() -> void:
	lv = (load("res://scenes/levels/moorprobe.tscn") as PackedScene).instantiate()
	add_child(lv)
	p = lv.get_node("Player"); rig = lv.get_node("CameraRig")
	tc = lv.get_node("Hud/TouchControls") as TouchControls
	await _wait(1.0)
	_ok("Keine Maus-Emulation aus Berührungen", not ProjectSettings.get_setting("input_devices/pointing/emulate_mouse_from_touch"))
	_touch(9, Vector2(640, 360), true); await _wait(0.05); _touch(9, Vector2(640, 360), false)
	_ok("Erste Berührung blendet die Steuerung ein", tc.visible)
	await _put(Vector3(0, 3.2, 38.0)); await _wait(0.3)
	var h: float = tc.size.y
	var r: float = tc.config.stick_radius * h
	var s0: Vector2 = Vector2(h * 0.3, h * 0.72)
	# Stick: fein (Schleichen) und voll (Rennen), Mitte wandert mit
	_touch(0, s0, true); await _drag(0, s0, s0 + Vector2(r * 0.3, 0)); await _wait(0.1)
	var fine: float = Input.get_action_strength(&"move_right")
	await _drag(0, s0 + Vector2(r * 0.3, 0), s0 + Vector2(r * 1.6, 0)); await _wait(0.1)
	var full: float = Input.get_action_strength(&"move_right")
	_ok("Stick: kleiner Ausschlag = Schleichen, großer = Rennen", fine > 0.02 and fine < 0.35 and full > 0.98, "%.2f / %.2f" % [fine, full])
	_ok("Stick-Mitte wandert mit, wenn der Daumen über den Rand rutscht", tc.stick.origin.x > s0.x + r * 0.5)
	var start: Vector3 = p.global_position
	await _wait(0.6)
	var moved: float = (p.global_position - start).length()
	_touch(0, s0 + Vector2(r * 1.6, 0), false); await _wait(0.4)
	_ok("Rusty rennt mit dem Stick und bleibt beim Loslassen stehen", moved > 2.5 and p.velocity.length() < 0.5 and Input.get_action_strength(&"move_right") == 0.0,
		"%.1f m, danach %.2f m/s" % [moved, p.velocity.length()])
	# Kamera: Wischen rechts dreht, danach kurzes Nachgleiten, dann Ruhe
	var c0: Vector2 = Vector2(tc.size.x * 0.62, h * 0.35)
	var yaw0: float = rig.yaw
	_touch(1, c0, true); await _drag(1, c0, c0 + Vector2(-h * 0.25, 0), 10)
	var yaw1: float = rig.yaw
	_touch(1, c0 + Vector2(-h * 0.25, 0), false)
	await _wait(0.06)
	var yaw2: float = rig.yaw
	await _wait(0.8)
	var yaw3: float = rig.yaw
	await _wait(0.3)
	_ok("Kamera: Wischen dreht (≈ 57°), gleitet kurz nach und steht dann", rad_to_deg(angle_difference(yaw0, yaw1)) > 35.0 and absf(angle_difference(yaw1, yaw2)) > 0.0001
		and absf(angle_difference(yaw3, rig.yaw)) < 0.001, "%.0f° + Nachgleiten %.1f°" % [rad_to_deg(angle_difference(yaw0, yaw1)), rad_to_deg(angle_difference(yaw1, yaw3))])
	# Sprung-Knopf, gleichzeitig mit dem Stick (zwei Finger)
	var jb: TouchButton = _btn(&"jump")
	_touch(0, s0, true); await _drag(0, s0, s0 + Vector2(0, -r), 4)
	_touch(2, jb.center, true); await _wait(0.12)
	var up: bool = p.velocity.y > 3.0 or not p.is_on_floor()
	_touch(2, jb.center, false); _touch(0, s0 + Vector2(0, -r), false)
	_ok("Zwei Finger: laufen und springen gleichzeitig", up)
	await _wait(1.2)
	# Ein Daumen: vom Ducken-Knopf auf Sprung rutschen = Salto
	var cb: TouchButton = _btn(&"crouch")
	var salto: bool = false
	_touch(3, cb.center, true); await _wait(0.15)
	await _drag(3, cb.center, jb.center, 6)
	for k in 20:
		await get_tree().physics_frame
		salto = salto or p.state_machine.state_name() == &"Salto"
	_touch(3, jb.center, false)
	await _wait(0.1)
	_ok("Ein Daumen: Ducken -> Sprung rutschen ergibt den Salto", salto and not Input.is_action_pressed(&"crouch") and not Input.is_action_pressed(&"jump"))
	await _wait(1.5)
	# Benutzen-Knopf leuchtet mit Text an der Zeiger-Kurbel und stellt die Uhr
	await _put(N("Dorf/Kurbel").global_position + Vector3(0, 0, -1.2)); await _wait(0.3)
	var ub: TouchButton = _btn(&"interact")
	var lit: bool = ub.highlight and ub.label.begins_with("Uhr vor")
	var ph: int = WorldClock.phase
	_touch(4, ub.center, true); await _wait(0.1); _touch(4, ub.center, false); await _wait(0.3)
	_ok("Benutzen-Knopf leuchtet mit „Uhr vor (…)“ und stellt die Uhr", lit and WorldClock.phase == (ph + 1) % 4, "Text „%s“" % ub.label)
	# Tipp-Knopf (H)
	var hb: TouchButton = _btn(&"hint")
	_touch(5, hb.center, true); await _wait(0.1); _touch(5, hb.center, false); await _wait(0.3)
	await _unlock()
	_ok("Tipp-Knopf fragt Pip", GameState.journal.size() > 0, str(GameState.journal))
	# Zielen-Knopf (Ego-Blick) an und aus
	var ab: TouchButton = _btn(&"first_person")
	_touch(6, ab.center, true); await _wait(0.1); _touch(6, ab.center, false); await _wait(0.3)
	var fp_on: bool = rig.first_person and ab.label == "Zurück"
	_touch(6, ab.center, true); await _wait(0.1); _touch(6, ab.center, false); await _wait(0.3)
	_ok("Zielen-Knopf schaltet den Ego-Blick an und wieder aus", fp_on and not rig.first_person)
	# Dialog: ein Tipp irgendwo blättert weiter
	var box: DialogueBox = lv.get_node("DialogueBox") as DialogueBox
	EventBus.dialogue_requested.emit(PackedStringArray(["intro_1", "intro_2"]), self); await _wait(0.6)
	var free_spot: Vector2 = Vector2(tc.size.x * 0.6, h * 0.14)   # frei: kein Knopf, nicht Stick-Seite
	for k in 4:
		_touch(7, free_spot, true); await _wait(0.1); _touch(7, free_spot, false); await _wait(0.35)
	_ok("Dialog: Tippen irgendwo blättert weiter und schließt", not box.is_open() and not p.input_locked and not Input.is_action_pressed(&"jump"))
	# Doppelt tippen auf der Kamera-Seite: Kamera hinter Rusty
	rig.yaw_goal = p.facing + 2.0; rig.yaw = rig.yaw_goal; await _wait(0.2)
	var dt: InputEventScreenTouch = InputEventScreenTouch.new()
	dt.index = 8; dt.position = _win(free_spot); dt.pressed = true; dt.double_tap = true
	Input.parse_input_event(dt); await _wait(0.05); _touch(8, free_spot, false); await _wait(0.8)
	_ok("Doppeltippen dreht die Kamera hinter Rusty", absf(angle_difference(rig.yaw, p.facing)) < 0.1, "%.0f°" % rad_to_deg(angle_difference(rig.yaw, p.facing)))
	# Ein Daumen: vom Sprung-Knopf weiterwischen dreht die Kamera, Sprung bleibt gehalten (Flattern)
	var yaw_j: float = rig.yaw
	_touch(2, jb.center, true); await _wait(0.05)
	await _drag(2, jb.center, jb.center + Vector2(-h * 0.35, -h * 0.05), 10)
	var held: bool = Input.is_action_pressed(&"jump")
	_touch(2, jb.center + Vector2(-h * 0.35, -h * 0.05), false); await _wait(0.6)
	_ok("Vom Sprung-Knopf wischen: Kamera dreht, Sprung bleibt gedrückt", held and absf(rad_to_deg(angle_difference(yaw_j, rig.yaw))) > 20.0 and not Input.is_action_pressed(&"jump"),
		"%.0f°" % rad_to_deg(angle_difference(yaw_j, rig.yaw)))
	# Optionen: Kamera-Tempo umschalten, außerhalb tippen schließt
	_touch(9, tc.options.center, true); await _wait(0.05); _touch(9, tc.options.center, false); await _wait(0.1)
	var opened: bool = tc.settings.open
	tc.queue_redraw(); await _wait(0.1)
	_touch(9, tc.settings._rects[0].get_center(), true); await _wait(0.05); _touch(9, tc.settings._rects[0].get_center(), false); await _wait(0.1)
	var faster: bool = tc.settings.camera_factor() > 1.2
	_touch(9, Vector2(20, 20), true); await _wait(0.05); _touch(9, Vector2(20, 20), false); await _wait(0.1)
	_ok("Optionen: öffnen, Kamera schneller stellen, daneben tippen schließt", opened and faster and not tc.settings.open)
	DirAccess.remove_absolute(TouchSettings.PATH)
	# Handy-Leistungsprofil: 3D-Auflösung runter, kein MSAA
	Graphics.level = 0                                         # Handy-Profil gilt für die sparsame Stufe (Standard im Browser)
	Device.apply_mobile()
	_ok("Handy-Profil: 3D-Auflösung skaliert, kein MSAA, 60 fps", get_tree().root.scaling_3d_scale < 0.95 and get_tree().root.msaa_3d == Viewport.MSAA_DISABLED and Engine.max_fps == 60,
		"3D %.0f%%" % (get_tree().root.scaling_3d_scale * 100.0))
	_ok("Nichts bleibt hängen", not Input.is_action_pressed(&"jump") and not Input.is_action_pressed(&"crouch") and Input.get_vector("move_left", "move_right", "move_forward", "move_back") == Vector2.ZERO)
	_report("Touch-Steuerung")
	get_tree().quit(1 if fails > 0 else 0)
