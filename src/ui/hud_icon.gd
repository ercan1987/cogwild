@tool
class_name HudIcon
extends Control
## Kleine, gezeichnete HUD-Symbole (keine Bilddateien nötig): Zahnrad, Schraube, Schraubwichtel, Roboter, Öldose, Schlüssel.

@export var kind: StringName = &"gear":
	set(v):
		kind = v
		queue_redraw()

const OUTLINE: Color = Color(0.1, 0.06, 0.12)


func _draw() -> void:
	var c: Vector2 = size * 0.5
	var r: float = minf(size.x, size.y) * 0.42
	match kind:
		&"gear": _gear(c, r)
		&"screw": _screw(c, r)
		&"robot": _robot(c, r)
		&"oil_can": _oil_can(c, r)
		&"clock_key": _key(c, r)
		&"wichtel": _wichtel(c, r)


func _gear(c: Vector2, r: float) -> void:
	var pts: PackedVector2Array = []
	for i in 40:
		var a: float = TAU * i / 40.0
		var rr: float = r if (i / 2) % 2 == 0 else r * 0.78
		pts.append(c + Vector2.from_angle(a) * rr)
	draw_colored_polygon(pts, Color(1, 0.78, 0.2))
	pts.append(pts[0])
	draw_polyline(pts, OUTLINE, 2.5)
	draw_circle(c, r * 0.3, Color(0.8, 0.5, 0.1))


func _screw(c: Vector2, r: float) -> void:
	draw_circle(c, r * 0.8, Color(0.95, 0.84, 0.55))
	draw_arc(c, r * 0.8, 0, TAU, 24, OUTLINE, 2.5)
	draw_line(c + Vector2(-r * 0.55, -r * 0.2), c + Vector2(r * 0.55, r * 0.2), OUTLINE, 4.0)


func _robot(c: Vector2, r: float) -> void:
	draw_rect(Rect2(c - Vector2(r * 0.6, r * 0.5), Vector2(r * 1.2, r * 1.1)), Color(0.55, 0.75, 0.9))
	draw_rect(Rect2(c - Vector2(r * 0.6, r * 0.5), Vector2(r * 1.2, r * 1.1)), OUTLINE, false, 2.5)
	draw_circle(c + Vector2(-r * 0.25, 0), r * 0.17, Color.WHITE)
	draw_circle(c + Vector2(r * 0.25, 0), r * 0.17, Color.WHITE)
	draw_line(c + Vector2(0, -r * 0.5), c + Vector2(0, -r * 0.9), OUTLINE, 3.0)
	draw_circle(c + Vector2(0, -r * 0.95), r * 0.12, Color(1, 0.4, 0.3))


func _oil_can(c: Vector2, r: float) -> void:
	var body: Rect2 = Rect2(c - Vector2(r * 0.55, r * 0.55), Vector2(r * 1.1, r * 1.3))
	draw_rect(body, Color(0.2, 0.5, 0.85))
	draw_rect(Rect2(body.position + Vector2(0, r * 0.45), Vector2(r * 1.1, r * 0.3)), Color(0.9, 0.25, 0.2))
	draw_rect(body, OUTLINE, false, 2.5)
	draw_line(c + Vector2(r * 0.3, -r * 0.55), c + Vector2(r * 0.8, -r * 1.0), Color(0.95, 0.84, 0.55), 4.0)


func _key(c: Vector2, r: float) -> void:
	var gold: Color = Color(0.95, 0.84, 0.55)
	draw_line(c + Vector2(0, -r * 0.1), c + Vector2(0, r * 0.95), gold, 5.0)
	draw_circle(c + Vector2(-r * 0.45, -r * 0.45), r * 0.4, gold)
	draw_circle(c + Vector2(r * 0.45, -r * 0.45), r * 0.4, gold)
	draw_arc(c + Vector2(-r * 0.45, -r * 0.45), r * 0.4, 0, TAU, 16, OUTLINE, 2.0)
	draw_arc(c + Vector2(r * 0.45, -r * 0.45), r * 0.4, 0, TAU, 16, OUTLINE, 2.0)


func _wichtel(c: Vector2, r: float) -> void:
	draw_circle(c + Vector2(0, r * 0.25), r * 0.62, Color(1.0, 0.86, 0.72))      # Gesicht
	draw_arc(c + Vector2(0, r * 0.25), r * 0.62, 0, TAU, 24, OUTLINE, 2.5)
	draw_circle(c + Vector2(-r * 0.24, r * 0.15), r * 0.14, Color.WHITE)
	draw_circle(c + Vector2(r * 0.24, r * 0.15), r * 0.14, Color.WHITE)
	draw_circle(c + Vector2(-r * 0.24, r * 0.17), r * 0.06, OUTLINE)
	draw_circle(c + Vector2(r * 0.24, r * 0.17), r * 0.06, OUTLINE)
	var hat: Rect2 = Rect2(c + Vector2(-r * 0.9, -r * 0.85), Vector2(r * 1.8, r * 0.6))      # Schraubenkopf als Hut
	draw_rect(hat, Color(0.95, 0.76, 0.3))
	draw_rect(hat, OUTLINE, false, 2.5)
	draw_line(c + Vector2(-r * 0.5, -r * 0.55), c + Vector2(r * 0.5, -r * 0.55), OUTLINE, 3.5)

