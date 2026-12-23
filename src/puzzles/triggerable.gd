@tool
class_name Triggerable
extends Node3D
## Basis aller auslösbaren Rätsel-Objekte (Schalter, Zielscheiben, Gegnergruppen, Grabstellen).
## Meldet sich genau einmal mit completed(self). Ein LogicCounter sammelt diese Meldungen.

signal completed(source: Triggerable)

var is_completed: bool = false


func complete() -> void:
	if is_completed:
		return
	is_completed = true
	_on_completed()
	completed.emit(self)
	if not Engine.is_editor_hint():
		EventBus.progress_changed.emit()


## Wieder scharf machen (z. B. Kurbel, die zurückdreht).
func reset() -> void:
	is_completed = false


## Für Unterklassen: optischer Effekt beim Auslösen.
func _on_completed() -> void:
	pass
