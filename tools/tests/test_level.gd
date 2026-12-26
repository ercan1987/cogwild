class_name TestLevel
## Welche Szene die Tests von Welt 1 laden: die bisherige, oder – mit der Umgebungsvariable COGWILD_LEVEL – eine andere
## (z. B. res://scenes/levels/klapperklippen_neu.tscn, Welt 1 im neuen Look auf derselben Lauffläche).


static func world1() -> String:
	var other: String = OS.get_environment("COGWILD_LEVEL")
	return other if not other.is_empty() else "res://scenes/levels/klapperklippen.tscn"
