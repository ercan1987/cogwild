extends Node
## Weltuhr (Autoload "WorldClock"): Tageszeit der ganzen Insel. Zeiger-Kurbeln stellen sie weiter;
## Wasser, Licht, Plattformen und Bewohner reagieren über EventBus.world_time_changed.

const MORGEN: int = 0
const MITTAG: int = 1
const ABEND: int = 2
const NACHT: int = 3

var config: TimeOfDayConfig = preload("res://resources/time_of_day.tres")
var phase: int = MITTAG


func _ready() -> void:
	phase = config.start_phase


## Neue Welt / Neustart: zurück auf die Startzeit, ohne Übergang.
func reset() -> void:
	set_phase(config.start_phase)


func set_phase(p: int) -> void:
	phase = posmod(p, config.phase_count())
	EventBus.world_time_changed.emit(phase)


func advance() -> void:
	set_phase(phase + 1)


func retreat() -> void:
	set_phase(phase - 1)


func is_phase(p: int) -> bool:
	return phase == p


func name_id(p: int = -1) -> String:
	return config.name_ids[posmod(phase if p < 0 else p, config.phase_count())]
