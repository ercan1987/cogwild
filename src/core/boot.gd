extends Node
## Startszene: wählt das Level. Im Browser entscheidet die Adresse (/trainingsplatz/ = Trainingsplatz),
## /probe/ = Moorprobe (Meilenstein M0), /marlo/ = Figurenbühne mit Marlo, sonst startet Welt 1. Mit dem Startargument "--trainingsplatz" geht es auf dem PC direkt zum Übungsplatz.

const WORLD_1: String = "res://scenes/levels/klapperklippen.tscn"
const TRAINING: String = "res://scenes/levels/trainingsplatz.tscn"
const PROBE: String = "res://scenes/levels/moorprobe.tscn"
const FIGURE: String = "res://scenes/characters/marlo_buehne.tscn"


func _ready() -> void:
	var target: String = WORLD_1
	if OS.has_feature("web"):
		var path: Variant = JavaScriptBridge.eval("window.location.pathname", true)
		if path is String and (path as String).contains("trainingsplatz"):
			target = TRAINING
		elif path is String and (path as String).contains("probe"):
			target = PROBE
		elif path is String and (path as String).contains("marlo"):
			target = FIGURE
	elif "--trainingsplatz" in OS.get_cmdline_user_args():
		target = TRAINING
	elif "--probe" in OS.get_cmdline_user_args():
		target = PROBE
	elif "--marlo" in OS.get_cmdline_user_args():
		target = FIGURE
	get_tree().change_scene_to_file.call_deferred(target)
