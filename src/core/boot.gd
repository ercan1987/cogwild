extends Node
## Startszene: wählt das Level. Im Browser entscheidet die Adresse (/trainingsplatz/ = Trainingsplatz),
## /probe/ = Moorprobe (Meilenstein M0), /grafik/ = Grafikprobe, /welt1/ = Welt 1 im neuen Look, /berg/ = der Berg (Klapperklippen 3.0),
## /flug/ = der Berg mit geschenktem Flug (Odette trägt Marlo, zum Ausprobieren), /marlo/, /odette/, /helden/ = Figurenbühnen,
## sonst startet Welt 1. Am PC wählen Startargumente das Level: "--trainingsplatz", "--berg", "--flug" …

const WORLD_1: String = "res://scenes/levels/klapperklippen.tscn"
const TRAINING: String = "res://scenes/levels/trainingsplatz.tscn"
const PROBE: String = "res://scenes/levels/moorprobe.tscn"
const LOOK: String = "res://scenes/levels/grafikprobe.tscn"     ## /grafik/ = Grafikprobe (neuer Look der Klapperklippen)
const WORLD_1_NEW: String = "res://scenes/levels/klapperklippen_neu.tscn"   ## /welt1/ = Welt 1 im neuen Look (Umbau, bis sie die alte ablöst)
const MOUNTAIN: String = "res://scenes/levels/berg.tscn"       ## /berg/ = Klapperklippen 3.0, der Berg (Schritt K1: von außen begehbar)
const FIGURE: String = "res://scenes/characters/%s_buehne.tscn"   ## /marlo/, /odette/, /helden/


func _ready() -> void:
	var target: String = WORLD_1
	if OS.has_feature("web"):
		var path: Variant = JavaScriptBridge.eval("window.location.pathname", true)
		if path is String and (path as String).contains("trainingsplatz"):
			target = TRAINING
		elif path is String and (path as String).contains("grafik"):
			target = LOOK
		elif path is String and (path as String).contains("welt1"):
			target = WORLD_1_NEW
		elif path is String and (path as String).contains("/berg"):
			target = MOUNTAIN
		elif path is String and (path as String).contains("/flug"):
			target = MOUNTAIN
			GameState.gifts = ["flight"]
		elif path is String and (path as String).contains("probe"):
			target = PROBE
		for who: String in ["marlo", "odette", "helden"]:
			if path is String and (path as String).contains(who):
				target = FIGURE % who
	elif "--trainingsplatz" in OS.get_cmdline_user_args():
		target = TRAINING
	elif "--grafik" in OS.get_cmdline_user_args():
		target = LOOK
	elif "--welt1" in OS.get_cmdline_user_args():
		target = WORLD_1_NEW
	elif "--berg" in OS.get_cmdline_user_args():
		target = MOUNTAIN
	elif "--flug" in OS.get_cmdline_user_args():
		target = MOUNTAIN
		GameState.gifts = ["flight"]
	elif "--probe" in OS.get_cmdline_user_args():
		target = PROBE
	else:
		for who: String in ["marlo", "odette", "helden"]:
			if ("--" + who) in OS.get_cmdline_user_args():
				target = FIGURE % who
	get_tree().change_scene_to_file.call_deferred(target)
