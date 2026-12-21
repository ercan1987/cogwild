@tool
class_name HudHealth
extends Control
## Lebensenergie als Honigwaben-Reihe (Rusty ist ein Honigdachs). Volle Waben leuchten honiggelb.

@export var current: int = 5:
	set(v):
		current = v
		queue_redraw()
@export var maximum: int = 5:
	set(v):
		maximum = v
		custom_minimum_size = Vector2(maximum * cell * 0.9 + cell * 0.2, cell * 1.05)
		queue_redraw()
@export var cell: float = 44.0

var pulse: float = 0.0


func _process(delta: float) -> void:
	if pulse > 0.0:
		pulse = maxf(0.0, pulse - delta * 3.0)
		queue_redraw()


func _draw() -> void:
	for i in maximum:
		var c: Vector2 = Vector2(cell * 0.55 + i * cell * 0.9, cell * 0.52 + (cell * 0.12 if i % 2 else 0.0))
		var full: bool = i < current
		var grow: float = 1.0 + (pulse * 0.25 if i == current else 0.0)
		var pts: PackedVector2Array = []
		for k in 6:
			pts.append(c + Vector2.from_angle(TAU * k / 6.0 + PI / 6.0) * cell * 0.46 * grow)
		draw_colored_polygon(pts, Color(1, 0.72, 0.18) if full else Color(0.25, 0.2, 0.28, 0.8))
		if full:
			draw_circle(c + Vector2(-cell * 0.1, -cell * 0.12), cell * 0.09, Color(1, 0.95, 0.7, 0.9))
		pts.append(pts[0])
		draw_polyline(pts, Color(0.1, 0.06, 0.12), 3.0)
