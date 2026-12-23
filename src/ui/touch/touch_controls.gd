class_name TouchControls
extends Control
## Touch-Steuerung für Handy/Tablet: linker Daumen = schwebender Stick, rechte Seite = Kamera wischen,
## Knöpfe für Sprung, Hieb, Ducken, Benutzen (+ Tipp, Pip zurück). Mehrere Finger gleichzeitig.
## Vom Ducken-Knopf auf Sprung/Hieb rutschen = beides gedrückt (Salto, Ramm-Faust) mit einem Daumen.
## Erscheint auf Mobilgeräten sofort, sonst bei der ersten Berührung.

@export var config: TouchConfig = preload("res://resources/touch_config.tres")
@export var font: Font

var stick: TouchStick = TouchStick.new()
var cam: TouchCamera = TouchCamera.new()
var buttons: Array[TouchButton] = []
var router: TouchRouter = TouchRouter.new()
var _use: TouchButton
var _pip: TouchButton


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	stick.config = config
	cam.config = config
	router.controls = self
	_use = TouchButton.new(&"interact", "F", Vector2(0.15, 0.45))
	_pip = TouchButton.new(&"respawn", "Pip zurück", Vector2(0.15, 0.68), 0, 0.8)
	_pip.visible = false
	buttons = [TouchButton.new(&"jump", "Sprung", Vector2(0.17, 0.2), 0, config.jump_scale),
		TouchButton.new(&"attack", "Hieb", Vector2(0.4, 0.13)), TouchButton.new(&"crouch", "Ducken", Vector2(0.38, 0.36)),
		_use, _pip, TouchButton.new(&"hint", "?", Vector2(0.08, 0.2), 1, 0.6)]
	EventBus.pip_solo_changed.connect(func(on: bool) -> void: _pip.visible = on)
	visible = TouchControls.is_mobile()
	_layout()


static func is_mobile() -> bool:
	return OS.has_feature("web_android") or OS.has_feature("web_ios") or OS.has_feature("android") or OS.has_feature("ios")


func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED:
		_layout()
	elif what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_WM_WINDOW_FOCUS_OUT:
		router.release_everything()


func _layout() -> void:
	for b: TouchButton in buttons:
		b.layout(size, config.button_radius * size.y)


func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		var t: InputEventScreenTouch = event as InputEventScreenTouch
		if not visible:
			visible = true
			_layout()
		if t.pressed:
			router.press(t.index, t.position)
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
	var text: String = _prompt_text()
	_use.highlight = text != ""
	_use.label = text.get_slice("\n", 0).trim_prefix("F").trim_prefix(":").strip_edges() if text != "" else "F"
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
	stick.draw(self, config.stick_radius * size.y, config.opacity_pressed)
	for b: TouchButton in buttons:
		b.draw(self, font, config)
