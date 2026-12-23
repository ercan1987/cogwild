class_name Mechanism
extends Node
## Uhrwerk-Antrieb: steht still, bis trigger() kommt (z. B. Hemmung eingesetzt). Dann drehen alle
## Rotatoren mit ihren Geschwindigkeiten, und abhängige Teile (Kuckuckstür) arbeiten.

@export var rotators: Array[NodePath] = []
@export var speeds: PackedFloat32Array = []
## Kamera zeigt kurz das anlaufende Uhrwerk (Pfad auf einen der Rotatoren; leer = keine Kamerafahrt).
@export var showcase_target: NodePath

var running: bool = false


func _ready() -> void:
	for p: NodePath in rotators:
		(get_node(p) as Rotator).degrees_per_second = 0.0


func trigger() -> void:
	if running:
		return
	running = true
	EventBus.progress_changed.emit()
	if not GameState.restoring:
		EventBus.hud_message.emit("uhrwerk_laeuft")
	if has_node(showcase_target):
		EventBus.showcase_requested.emit(get_node(showcase_target) as Node3D, 3.0)
	for i: int in rotators.size():
		var r: Rotator = get_node(rotators[i]) as Rotator
		create_tween().tween_property(r, "degrees_per_second", speeds[mini(i, speeds.size() - 1)], 1.5)
