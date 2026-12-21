class_name PlayerSwim
extends Node
## Wasser-Zustand des Spielers: in welchem Wasser er steckt, wie tief, und der Luftvorrat beim Tauchen.
## WaterVolume setzt "water"; ohne Luft kostet es alle paar Sekunden ein Segment.

const UNDERWATER_STATES: Array[StringName] = [&"Dive", &"Torpedo"]
const WATER_STATES: Array[StringName] = [&"Swim", &"Dive", &"Torpedo"]

@onready var player: Player = owner as Player

var water: WaterVolume  ## das Wasser mit der höchsten Oberfläche, in dem Rusty gerade steckt
var _waters: Array[WaterVolume] = []
var air: float = 0.0
var _drown_t: float = 0.0
var _was_shown: bool = false


func _ready() -> void:
	air = player.movement.air_time


## Wie tief stehen Rustys Füße unter der Oberfläche? (negativ = über Wasser)
func depth() -> float:
	return water.surface_y() - player.global_position.y if water else -999.0


## WaterVolumes melden sich hier an/ab; überlappen sich zwei (Meer + See), zählt das höhere.
func enter_water(w: WaterVolume) -> void:
	if not w in _waters:
		_waters.append(w)
	_pick_water()


func exit_water(w: WaterVolume) -> void:
	_waters.erase(w)
	_pick_water()


func _pick_water() -> void:
	water = null
	for w: WaterVolume in _waters:
		if water == null or w.surface_y() > water.surface_y():
			water = w


func in_water_state() -> bool:
	return player.state_machine.state_name() in WATER_STATES


func refill() -> void:
	air = player.movement.air_time
	_drown_t = 0.0


func _physics_process(delta: float) -> void:
	var c: MovementConfig = player.movement
	var under: bool = player.state_machine.state_name() in UNDERWATER_STATES and depth() > 1.6
	if under:
		air = maxf(0.0, air - delta)
	else:
		air = minf(c.air_time, air + delta * c.air_time)  # an der Luft sofort wieder voll
	if under and air <= 0.0:
		_drown_t -= delta
		if _drown_t <= 0.0:
			_drown_t = c.drown_interval
			player.damage.drown_tick()
	if under or _was_shown:
		EventBus.air_changed.emit(air / c.air_time, under)
	_was_shown = under
