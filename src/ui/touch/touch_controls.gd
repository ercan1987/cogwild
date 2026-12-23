class_name TouchControls
extends Control
## Touch-Steuerung für Handy/Tablet: linker Daumen = schwebender Stick (Ruheplatz sichtbar), rechte Seite =
## Kamera wischen (doppelt tippen = hinter Rusty), Knöpfe für Sprung, Hieb, Ducken, Benutzen, Zielen.
## Vom Sprung-Knopf weiterwischen dreht die Kamera (ein Daumen reicht). Während Dialogen und Kamerafahrten
## genügt ein Tipp irgendwo. „Optionen“: Kamera-Tempo, Knopfgröße, Auto-Kamera, Linkshänder.

@export var config: TouchConfig = preload("res://resources/touch_config.tres")
@export var font: Font

var stick: TouchStick = TouchStick.new()
var cam: TouchCamera = TouchCamera.new()
var buttons: Array[TouchButton] = []
var router: TouchRouter = TouchRouter.new()
var settings: TouchSettings = TouchSettings.new()
var options: TouchButton
var _use: TouchButton
var _aim: TouchButton
var _pip: TouchButton


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	settings.load_saved()
	stick.config = config
	cam.config = config
	cam.settings = settings
	router.controls = self
	var m: float = config.edge_margin
	_use = TouchButton.new(&"interact", "Nutzen", Vector2(0.17 + m, 0.5 + m))
	_aim = TouchButton.new(&"first_person", "Zielen", Vector2(0.64 + m, 0.16 + m), 0, 0.72)
	_pip = TouchButton.new(&"respawn", "Pip zurück", Vector2(0.17 + m, 0.74 + m), 0, 0.8)
	_pip.visible = false
	options = TouchButton.new(&"", "Optionen", Vector2(0.11 + m, 0.09), 2, 0.55)
	buttons = [TouchButton.new(&"jump", "Sprung", Vector2(0.19 + m, 0.24 + m), 0, config.jump_scale),
		TouchButton.new(&"attack", "Hieb", Vector2(0.43 + m, 0.16 + m)), TouchButton.new(&"crouch", "Ducken", Vector2(0.41 + m, 0.4 + m)),
		_use, _aim, _pip, TouchButton.new(&"hint", "?", Vector2(0.27 + m, 0.09), 2, 0.55), options]
	EventBus.pip_solo_changed.connect(func(on: bool) -> void: _pip.visible = on)
	EventBus.first_person_toggled.connect(func(on: bool) -> void: _aim.label = "Zurück" if on else "Zielen")
	visible = TouchControls.is_mobile()
	if visible:   # Kamera-Einstellungen nur, wenn wirklich mit Touch gespielt wird
		_apply_settings.call_deferred()
	else:
		_layout()


static func is_mobile() -> bool:
	if OS.has_feature("web_android") or OS.has_feature("web_ios") or OS.has_feature("android") or OS.has_feature("ios"):
		return true
	return OS.has_feature("web") and bool(JavaScriptBridge.eval("matchMedia('(pointer: coarse)').matches", true))


func _apply_settings() -> void:
	settings.apply_camera(get_tree().get_first_node_in_group(&"camera_rig") as CameraRig)
	_layout()


func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED:
		_layout()
	elif what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_WM_WINDOW_FOCUS_OUT:
		router.release_everything()


func _layout() -> void:
	for b: TouchButton in buttons:
		b.layout(size, config.button_radius * size.y * settings.size_factor(), settings.left_handed())


## Ruheplatz des Sticks (dort erscheint er als Schatten, solange kein Daumen drauf ist).
func stick_home() -> Vector2:
	var x: float = (0.26 + config.edge_margin) * size.y
	return Vector2(size.x - x if settings.left_handed() else x, size.y - (0.28 + config.edge_margin) * size.y)


func in_stick_zone(pos: Vector2) -> bool:
	var z: float = size.x * config.stick_zone
	return pos.x > size.x - z if settings.left_handed() else pos.x < z


func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		var t: InputEventScreenTouch = event as InputEventScreenTouch
		if not visible:
			visible = true
			_apply_settings()
		if t.pressed and settings.open:
			if settings.tap(t.position):
				_apply_settings()
		elif t.pressed:
			router.press(t.index, t.position, t.double_tap)
		else:
			router.lift(t.index)
		get_viewport().set_input_as_handled()
	elif event is InputEventScreenDrag:
		var d: InputEventScreenDrag = event as InputEventScreenDrag
		router.drag(d.index, d.position, d.relative)
		get_viewport().set_input_as_handled()


func _process(delta: float) -> void:
	if not visible:
		return
	stick.update(delta)
	cam.update(delta)
	router.update()
	var text: String = _prompt_text()
	_use.highlight = text != ""
	_use.label = text.get_slice("\n", 0).trim_prefix("F").trim_prefix(":").get_slice(" (", 0).strip_edges() if text != "" else "Nutzen"
	queue_redraw()


## Text des Benutzen-Hinweises, der gerade in der Welt sichtbar ist (z. B. „F Pumpen“), sonst leer.
func _prompt_text() -> String:
	for g: StringName in [&"interactable", &"npc"]:
		for n: Node in get_tree().get_nodes_in_group(g):
			if n.has_method(&"prompt_text"):
				var t: String = n.call(&"prompt_text")
				if t != "":
					return t
	return ""


func _draw() -> void:
	if size.y > size.x:   # Hochformat: Hinweis zum Drehen
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.05, 0.04, 0.08, 0.85))
		var msg: String = DialogueDB.line("touch_quer").text
		var fs: int = int(size.x * 0.06)
		var w: float = font.get_string_size(msg, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		draw_string(font, Vector2((size.x - w) * 0.5, size.y * 0.5), msg, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(1, 0.9, 0.6))
		return
	var r: float = config.stick_radius * size.y
	if not stick.active:   # Schatten-Stick zeigt, wo der Daumen hingehört
		draw_arc(stick_home(), r, 0.0, TAU, 48, Color(1, 1, 1, config.opacity * 0.45), 3.0, true)
		draw_circle(stick_home(), r * 0.42, Color(1, 1, 1, config.opacity * 0.25))
	stick.draw(self, r, config.opacity_pressed)
	for b: TouchButton in buttons:
		b.draw(self, font, config)
	settings.draw(self, size, font)
