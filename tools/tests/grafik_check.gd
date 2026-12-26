extends Node
## Prüft die Qualitätsstufen (Graphics) und das Einstellungsmenü: je Stufe den Berg laden und zählen, welche Modelle, wie viele
## Pflanzen und welche Detailweite gelten; Menü öffnen, wählen, übernehmen. Räumt die gespeicherten Einstellungen am Ende wieder weg.
##   godot --headless --fixed-fps 60 res://tools/tests/grafik_check.tscn

var _failed: int = 0


func _ready() -> void:
	DirAccess.remove_absolute(ProjectSettings.globalize_path(Graphics.FILE))
	var seen: Array[Dictionary] = []
	for level: int in Graphics.PRESETS.size():
		Graphics.choose(level, 0.0, false)
		var world: Node3D = (load("res://scenes/levels/berg.tscn") as PackedScene).instantiate() as Node3D
		add_child(world)
		await get_tree().create_timer(0.6).timeout
		var plants: int = 0
		for m: Node in world.get_node(^"Bewuchs").find_children("*", "MultiMeshInstance3D", true, false):
			plants += (m as MultiMeshInstance3D).multimesh.instance_count
		var lights: int = world.get_node(^"GrottenLicht").get_child_count()
		seen.append({"modell": (world.get_node(^"Bauten") as RendererModel).get_node(^"Modell").scene_file_path.get_file(), "pflanzen": plants,
				"weit": world.get_node(^"Sektoren").get(&"_distance"), "lichter": lights})
		print("Stufe %d %s: %s" % [level, Graphics.preset.title_id, seen[level]])
		world.free()
		await get_tree().process_frame
	_ok("Sparsam nimmt die ausgedünnten Modelle, Hoch die vollen", str(seen[0].modell).contains("leicht") and not str(seen[2].modell).contains("leicht"))
	_ok("Mittel bleibt bei ausgedünnten Modellen, zeigt aber mehr Pflanzen und weiter ausgearbeitet", str(seen[1].modell).contains("leicht")
			and int(seen[1].pflanzen) > int(seen[0].pflanzen) * 1.5 and float(seen[1].weit) > float(seen[0].weit) * 1.4)
	_ok("Hoch setzt alle Pflanzen, Ultra arbeitet weiter aus", int(seen[2].pflanzen) > int(seen[1].pflanzen) * 2 and float(seen[3].weit) > float(seen[2].weit) * 1.4)
	_ok("Laternenlicht gibt es ab Mittel", int(seen[0].lichter) == 0 and int(seen[1].lichter) > 0)
	Graphics.choose(0, 0.0, false)
	SettingsMenu.toggle()
	_ok("Menü offen: Spiel pausiert", SettingsMenu.is_open() and get_tree().paused)
	SettingsMenu.call(&"_step", "quality", 1)
	SettingsMenu.call(&"_step", "fps", 1)
	SettingsMenu.call(&"_step", "back", 1)
	_ok("Zurück verwirft die Auswahl und setzt das Spiel fort", not SettingsMenu.is_open() and not get_tree().paused and Graphics.level == 0 and not Graphics.show_fps)
	SettingsMenu.toggle()
	SettingsMenu.call(&"_step", "scale", 1)
	SettingsMenu.call(&"_step", "fps", 1)
	SettingsMenu.call(&"_step", "apply", 1)
	var cfg: ConfigFile = ConfigFile.new()
	cfg.load(Graphics.FILE)
	_ok("Übernehmen speichert", is_equal_approx(Graphics.scale_3d, 0.5) and Graphics.show_fps and is_equal_approx(float(cfg.get_value("grafik", "aufloesung", 0.0)), 0.5),
			"3D-Auflösung %.2f" % get_tree().root.scaling_3d_scale)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(Graphics.FILE))
	print("Fehlgeschlagen: %d" % _failed)
	get_tree().quit(_failed)


func _ok(what: String, good: bool, note: String = "") -> void:
	_failed += int(not good)
	print("%s  %s  %s" % ["OK    " if good else "FEHLER", what, note])
