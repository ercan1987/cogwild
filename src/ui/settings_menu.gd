extends CanvasLayer
## Autoload "SettingsMenu": Pausenmenü mit den Grafik-Einstellungen. Öffnen mit Esc, P oder Start am Gamepad, am Handy mit dem Knopf
## oben in der Mitte. Jede Zeile ist ein Knopf: Antippen oder Bestätigen schaltet weiter, links und rechts wählen. „Übernehmen“
## speichert; wechselt die Qualitätsstufe, lädt das Level neu – Modelle und Pflanzen werden beim Laden gewählt.

const SCALES: PackedFloat32Array = [0.0, 0.5, 0.75, 1.0]
const FONT: FontFile = preload("res://assets/fonts/LilitaOne-Regular.ttf")

var _level: int = 0
var _scale: int = 0
var _fps: bool = false
var _panel: Control
var _rows: Dictionary[String, Button] = {}
var _hint: Label
var _captured: bool = false


func _ready() -> void:
	layer = 90
	process_mode = Node.PROCESS_MODE_ALWAYS
	_build()
	_panel.visible = false


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"menu"):
		toggle()
		get_viewport().set_input_as_handled()


func is_open() -> bool:
	return _panel.visible


func toggle() -> void:
	_panel.visible = not _panel.visible
	get_tree().paused = _panel.visible
	if _panel.visible:
		_level = Graphics.level
		_scale = maxi(SCALES.find(Graphics.scale_3d), 0)
		_fps = Graphics.show_fps
		_captured = Input.mouse_mode == Input.MOUSE_MODE_CAPTURED
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		_refresh()
		_rows["quality"].grab_focus()
	elif _captured:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _build() -> void:
	var open: Button = _button("ui_menu", 20)
	open.visible = TouchControls.is_mobile()
	open.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	open.position.y = 8.0
	open.focus_mode = Control.FOCUS_NONE
	open.pressed.connect(toggle)
	add_child(open)
	_panel = ColorRect.new()
	(_panel as ColorRect).color = Color(0.05, 0.04, 0.09, 0.72)
	_panel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_panel)
	var centre: CenterContainer = CenterContainer.new()
	centre.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_panel.add_child(centre)
	var box: VBoxContainer = VBoxContainer.new()
	box.add_theme_constant_override(&"separation", 10)
	centre.add_child(box)
	box.add_child(_label("ui_settings", 40, Color(1, 0.88, 0.35)))
	for id: String in ["quality", "scale", "fps", "apply", "back"]:
		var row: Button = _button("", 26)
		row.custom_minimum_size = Vector2(620, 54)
		row.pressed.connect(_step.bind(id, 1))
		row.gui_input.connect(_on_row_input.bind(id))
		_rows[id] = row
		box.add_child(row)
		if id == "quality":
			_hint = _label("", 19, Color(0.92, 0.92, 1.0))
			_hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			_hint.custom_minimum_size = Vector2(620, 78)
			box.add_child(_hint)


func _on_row_input(event: InputEvent, id: String) -> void:
	for dir: int in [-1, 1]:
		if event.is_action_pressed(&"ui_left" if dir < 0 else &"ui_right") and id in ["quality", "scale", "fps"]:
			_step(id, dir)
			_rows[id].accept_event()


func _step(id: String, dir: int) -> void:
	match id:
		"quality":
			_level = posmod(_level + dir, Graphics.PRESETS.size())
			while not Graphics.available(_level):              # was dieser Build nicht enthält, wird übersprungen
				_level = posmod(_level + dir, Graphics.PRESETS.size())
		"scale": _scale = posmod(_scale + dir, SCALES.size())
		"fps": _fps = not _fps
		"apply": _apply()
		"back": toggle()
	if _panel.visible:
		_refresh()


func _apply() -> void:
	var reload: bool = _level != Graphics.level
	Graphics.choose(_level, SCALES[_scale], _fps)
	toggle()
	if reload:
		get_tree().reload_current_scene()


func _refresh() -> void:
	var preset: GraphicsPreset = load(Graphics.PRESETS[_level]) as GraphicsPreset
	_rows["quality"].text = "%s:   <  %s  >" % [_t("ui_quality"), _t(preset.title_id)]
	_rows["scale"].text = "%s:   <  %s  >" % [_t("ui_scale"), _t("ui_scale_auto") if SCALES[_scale] <= 0.0 else "%d %%" % roundi(SCALES[_scale] * 100.0)]
	_rows["fps"].text = "%s:   %s" % [_t("ui_fps"), _t("ui_on" if _fps else "ui_off")]
	_rows["apply"].text = _t("ui_apply_reload" if _level != Graphics.level else "ui_apply")
	_rows["back"].text = _t("ui_back")
	_hint.text = _t(preset.hint_id) + ("" if Graphics.available(Graphics.PRESETS.size() - 1) else "\n" + _t("ui_quality_web"))


func _t(id: String) -> String:
	return str(DialogueDB.line(id).text)


func _label(id: String, size: int, color: Color) -> Label:
	var l: Label = Label.new()
	l.text = _t(id) if id != "" else ""
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_override(&"font", FONT)
	l.add_theme_font_size_override(&"font_size", size)
	l.add_theme_color_override(&"font_color", color)
	l.add_theme_color_override(&"font_outline_color", Color(0.1, 0.06, 0.12))
	l.add_theme_constant_override(&"outline_size", 8)
	return l


func _button(id: String, size: int) -> Button:
	var b: Button = Button.new()
	b.text = _t(id) if id != "" else ""
	b.add_theme_font_override(&"font", FONT)
	b.add_theme_font_size_override(&"font_size", size)
	return b
