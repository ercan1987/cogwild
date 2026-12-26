extends Node
## Keine Scharte ist eine Grube: Von ihrem Boden führt ein begehbarer Weg zurück auf die Schulter. Geprüft auf den Stoßflächen des
## Levels: Höhenraster (1 m) um jede Scharte, dann Ausbreitung über Nachbarzellen, die höchstens STEP höher oder tiefer liegen
## (40° – die Figur läuft bis 45° und steigt Absätze bis 0,4 m). Scharten: tools/tests/berg_scharten.json (schreibt gen_berg.py).
##   godot --headless --fixed-fps 60 res://tools/tests/berg_scharten.tscn

const STEP: float = 0.85

var _space: PhysicsDirectSpaceState3D


func _ready() -> void:
	CameraFlight.allowed = false
	var level: Node3D = (load("res://scenes/levels/berg.tscn") as PackedScene).instantiate() as Node3D
	add_child(level)
	for i: int in 4:
		await get_tree().physics_frame
	_space = level.get_world_3d().direct_space_state
	var failed: int = 0
	for n: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://tools/tests/berg_scharten.json")):
		var out: Dictionary = _way_out(n)
		failed += int(not out.ok)
		print("%s  Stufe %d, Scharte bei %.0f°: Boden %.1f m unter der Schulter, %s" % ["OK    " if out.ok else "FEHLER", int(n.stufe), float(n.mitte),
				float(n.oben) - float(out.low), ("Weg hinaus, %d m lang" % int(out.steps)) if out.ok else ("kein Weg hinaus (%d Zellen erreicht, höchste %.1f)" % [int(out.cells), float(out.high)])])
	print("Fehlgeschlagen: %d" % failed)
	get_tree().quit(failed)


func _way_out(n: Dictionary) -> Dictionary:
	var top: float = float(n.oben)
	var axis: Vector2 = Vector2(n.achse[0], n.achse[1])
	var half: int = int(float(n.halb_m)) + 16
	var c: Vector2 = Vector2(n.boden[0], n.boden[2])
	var h: Dictionary[Vector2i, float] = {}
	for ix: int in range(-half, half + 1):
		for iz: int in range(-half, half + 1):
			var q: Vector2 = c + Vector2(ix, iz)
			var hit: Dictionary = _space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(q.x, top + 2.5, q.y), Vector3(q.x, top - 30.0, q.y), 1))
			if not hit.is_empty() and (hit.normal as Vector3).y > 0.6:
				h[Vector2i(ix, iz)] = (hit.position as Vector3).y
	var start: Vector2i = Vector2i(999, 999)
	for cell: Vector2i in h:                                   # Start: die Zelle auf dem Boden der Scharte, die ihrer Mitte am nächsten liegt
		if absf(h[cell] - float(n.boden[1])) < 1.2 and cell.length() < start.length():
			start = cell
	if not h.has(start):
		return {"ok": false, "steps": 0, "low": top, "cells": 0, "high": -1.0}
	var seen: Dictionary[Vector2i, int] = {start: 0}
	var todo: Array[Vector2i] = [start]
	var high: float = h.get(start, -999.0)
	while not todo.is_empty():
		var at: Vector2i = todo.pop_front()
		high = maxf(high, h[at])
		var dir: Vector2 = c + Vector2(at) - axis
		var off: float = absf(wrapf(rad_to_deg(dir.angle()) - float(n.mitte), -180.0, 180.0))
		if h[at] > top - 0.9 and off > float(n.halb):             # oben auf der Schulter und außerhalb der Scharte
			return {"ok": true, "steps": seen[at], "low": h[start], "cells": seen.size(), "high": high}
		for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var to: Vector2i = at + d
			if h.has(to) and not seen.has(to) and absf(h[to] - h[at]) <= STEP:
				seen[to] = seen[at] + 1
				todo.append(to)
	return {"ok": false, "steps": 0, "low": h.get(start, top), "cells": seen.size(), "high": high}
