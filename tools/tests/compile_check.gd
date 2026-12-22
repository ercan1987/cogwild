extends Node
## Lädt alle Skripte unter res://src im Projektkontext (mit Autoloads) und meldet Fehler.


func _ready() -> void:
	var bad: int = _scan("res://src")
	print("COMPILE_CHECK fehlerhaft: ", bad)
	get_tree().quit(1 if bad > 0 else 0)


func _scan(dir: String) -> int:
	var bad: int = 0
	for f: String in DirAccess.get_files_at(dir):
		if f.ends_with(".gd"):
			var s: Script = load(dir + "/" + f) as Script
			if s == null or not s.can_instantiate():
				print("FEHLER: ", dir + "/" + f)
				bad += 1
	for d: String in DirAccess.get_directories_at(dir):
		bad += _scan(dir + "/" + d)
	return bad
