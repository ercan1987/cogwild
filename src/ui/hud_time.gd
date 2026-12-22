class_name HudTime
extends Label
## Zeigt die aktuelle Tageszeit oben rechts – nur in Gebieten mit Weltuhr (Gruppe "time_environment").


func _ready() -> void:
	EventBus.world_time_changed.connect(func(_p: int) -> void: _refresh())
	_refresh.call_deferred()


func _refresh() -> void:
	visible = get_tree().get_first_node_in_group(&"time_environment") != null
	text = DialogueDB.line(WorldClock.name_id()).text
