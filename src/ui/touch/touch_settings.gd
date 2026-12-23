class_name TouchSettings
extends RefCounted
## Einstellungen der Touch-Steuerung, im Spiel über „Optionen“ (oben rechts) änderbar und gespeichert
## (user://touch.cfg): Kamera-Tempo, Knopfgröße, Auto-Kamera, Seite der Knöpfe. Jede Zeile wird
## durch Antippen weitergeschaltet.

const PATH: String = "user://touch.cfg"
const ROWS: Array[String] = ["kamera", "knoepfe", "auto", "seite"]
const NAMES: Dictionary = {
	"kamera": ["Kamera: langsam", "Kamera: normal", "Kamera: schnell"],
	"knoepfe": ["Knöpfe: klein", "Knöpfe: normal", "Knöpfe: groß"],
	"auto": ["Auto-Kamera: aus", "Auto-Kamera: normal", "Auto-Kamera: stark"],
	"seite": ["Knöpfe rechts", "Knöpfe links"],
}
const CAMERA: Array[float] = [0.7, 1.0, 1.45]
const SIZE: Array[float] = [0.85, 1.0, 1.2]

var values: Dictionary = {"kamera": 1, "knoepfe": 1, "auto": 2, "seite": 0}
var open: bool = false
var _rects: Array[Rect2] = []


func load_saved() -> void:
	var cf: ConfigFile = ConfigFile.new()
	if cf.load(PATH) == OK:
		for k: String in ROWS:
			values[k] = int(cf.get_value("touch", k, values[k]))


func save() -> void:
	var cf: ConfigFile = ConfigFile.new()
	for k: String in ROWS:
		cf.set_value("touch", k, values[k])
	cf.save(PATH)


func camera_factor() -> float:
	return CAMERA[int(values["kamera"])]


func size_factor() -> float:
	return SIZE[int(values["knoepfe"])]


func left_handed() -> bool:
	return int(values["seite"]) == 1


## Auto-Kamera: dreht hinter Rusty, wenn er läuft (aus / wie am PC / früher und schneller).
func apply_camera(rig: CameraRig) -> void:
	if rig == null:
		return
	rig.config.fov = 66.0   # auf dem kleinen Bildschirm etwas mehr Überblick
	rig.cam.fov = rig.config.fov
	var level: int = int(values["auto"])
	rig.config.auto_follow_max_deg = [0.0, 60.0, 110.0][level]
	rig.config.auto_follow_delay = [99.0, 1.2, 0.5][level]


## Tippen im offenen Menü: Zeile weiterschalten bzw. außerhalb schließen. true = etwas geändert.
func tap(pos: Vector2) -> bool:
	for i: int in _rects.size():
		if _rects[i].has_point(pos):
			var k: String = ROWS[i]
			values[k] = (int(values[k]) + 1) % (NAMES[k] as Array).size()
			save()
			return true
	open = false
	return false


func draw(c: CanvasItem, size: Vector2, font: Font) -> void:
	_rects.clear()
	if not open:
		return
	c.draw_rect(Rect2(Vector2.ZERO, size), Color(0.05, 0.04, 0.08, 0.7))
	var h: float = size.y * 0.13
	var w: float = size.y * 1.1
	var fs: int = int(h * 0.42)
	for i: int in ROWS.size():
		var r: Rect2 = Rect2(Vector2((size.x - w) * 0.5, size.y * 0.16 + i * h * 1.2), Vector2(w, h))
		_rects.append(r)
		c.draw_rect(r, Color(0.2, 0.15, 0.28, 0.95))
		c.draw_rect(r, Color(1, 0.85, 0.4), false, 3.0)
		var text: String = (NAMES[ROWS[i]] as Array)[int(values[ROWS[i]])]
		c.draw_string(font, r.position + Vector2(h * 0.3, h * 0.65), text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color.WHITE)
	var hint: String = "Antippen ändert – daneben tippen schließt"
	c.draw_string(font, Vector2((size.x - w) * 0.5, size.y * 0.16 + 4.0 * h * 1.2 + fs), hint, HORIZONTAL_ALIGNMENT_LEFT, -1, int(fs * 0.8), Color(1, 0.9, 0.6))
