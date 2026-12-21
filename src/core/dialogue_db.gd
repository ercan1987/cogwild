class_name DialogueDB
extends RefCounted
## Liest alle Dialogzeilen aus res://data/dialogues.csv (Spalten: id, speaker, text).
## Texte stehen nie im Code – Skripte kennen nur die IDs.

const PATH: String = "res://data/dialogues.csv"

static var _lines: Dictionary = {}


static func line(id: String) -> Dictionary:
	if _lines.is_empty():
		_load()
	if not _lines.has(id):
		push_warning("Dialog-ID fehlt: %s" % id)
		return {"speaker": "?", "text": "[%s]" % id}
	return _lines[id]


static func count() -> int:
	if _lines.is_empty():
		_load()
	return _lines.size()


static func has_line(id: String) -> bool:
	if _lines.is_empty():
		_load()
	return _lines.has(id)


static func _load() -> void:
	var f: FileAccess = FileAccess.open(PATH, FileAccess.READ)
	if f == null:
		push_error("Kann %s nicht öffnen" % PATH)
		return
	f.get_csv_line()  # Kopfzeile
	while not f.eof_reached():
		var row: PackedStringArray = f.get_csv_line()
		if row.size() >= 3 and not row[0].is_empty():
			_lines[row[0]] = {"speaker": row[1], "text": row[2]}
