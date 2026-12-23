class_name TouchButton
extends RefCounted
## Runder Touch-Knopf für eine Aktion. anchor = Lage in Anteilen der Bildschirmhöhe, gemessen von der
## Ecke (corner: 0 = unten rechts, 1 = oben links, 2 = oben rechts). Hält gedrückt, solange ein Finger drauf ist.

var action: StringName
var label: String
var anchor: Vector2
var corner: int = 0
var scale: float = 1.0
var visible: bool = true
var highlight: bool = false
var center: Vector2 = Vector2.ZERO
var radius: float = 40.0
var _holders: Dictionary = {}


func _init(a: StringName, text: String, at: Vector2, c: int = 0, s: float = 1.0) -> void:
	action = a
	label = text
	anchor = at
	corner = c
	scale = s


func layout(size: Vector2, base_radius: float, mirrored: bool = false) -> void:
	var h: float = size.y
	radius = base_radius * scale
	match corner:
		0: center = Vector2(size.x - anchor.x * h, size.y - anchor.y * h)
		1: center = Vector2(anchor.x * h, anchor.y * h)
		_: center = Vector2(size.x - anchor.x * h, anchor.y * h)
	if mirrored and corner == 0:   # Linkshänder: Knöpfe links, Stick rechts
		center.x = size.x - center.x


func hit(pos: Vector2, hit_scale: float) -> bool:
	return visible and pos.distance_to(center) <= radius * hit_scale


func is_pressed() -> bool:
	return not _holders.is_empty()


## Ein Finger (index) drückt bzw. lässt los; die Aktion ist gedrückt, solange irgendein Finger hält.
func hold(index: int, haptic_ms: int) -> void:
	if _holders.has(index):
		return
	if _holders.is_empty() and action != &"":
		TouchInput.send(action, true)
		if haptic_ms > 0:
			Input.vibrate_handheld(haptic_ms)
	_holders[index] = true


func release(index: int) -> void:
	if not _holders.erase(index):
		return
	if _holders.is_empty() and action != &"":
		TouchInput.send(action, false)


func release_all() -> void:
	for i: int in _holders.keys():
		release(i)


func draw(c: CanvasItem, font: Font, cfg: TouchConfig) -> void:
	if not visible:
		return
	var a: float = cfg.opacity_pressed if is_pressed() else cfg.opacity
	var fill: Color = Color(1, 0.8, 0.3, a * 0.55) if highlight else Color(0.15, 0.12, 0.2, a * 0.55)
	c.draw_circle(center, radius * (0.92 if is_pressed() else 1.0), fill)
	c.draw_arc(center, radius, 0.0, TAU, 40, Color(1, 1, 1, a), 3.0, true)
	var fs: int = int(maxf(radius * (0.42 if label.length() <= 2 else 0.3), c.get_viewport_rect().size.y * 0.026))
	var w: float = font.get_string_size(label, HORIZONTAL_ALIGNMENT_CENTER, -1, fs).x
	c.draw_string_outline(font, center + Vector2(-w * 0.5, fs * 0.35), label, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 6, Color(0, 0, 0, a))
	c.draw_string(font, center + Vector2(-w * 0.5, fs * 0.35), label, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(1, 1, 1, minf(1.0, a + 0.2)))
