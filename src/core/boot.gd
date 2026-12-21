extends Node
## Startszene: wählt das Level. Im Browser entscheidet die Adresse (/trainingsplatz/ = Trainingsplatz),
## sonst startet Welt 1. Mit dem Startargument "--trainingsplatz" geht es auf dem PC direkt zum Übungsplatz.

const WORLD_1: String = "res://scenes/levels/klapperklippen.tscn"
const TRAINING: String = "res://scenes/levels/trainingsplatz.tscn"


func _ready() -> void:
	var target: String = WORLD_1
	if OS.has_feature("web"):
		var path: Variant = JavaScriptBridge.eval("window.location.pathname", true)
		if path is String and (path as String).contains("trainingsplatz"):
			target = TRAINING
	elif "--trainingsplatz" in OS.get_cmdline_user_args():
		target = TRAINING
	get_tree().change_scene_to_file.call_deferred(target)
