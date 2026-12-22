class_name TimeOfDayConfig
extends Resource
## Werte der Weltuhr je Tageszeit (Index 0 Morgen, 1 Mittag, 2 Abend, 3 Nacht).
## Gezeiten: Morgen = Ebbe, Abend = Flut. Im Inspector live justierbar.

@export var name_ids: PackedStringArray = ["zeit_morgen", "zeit_mittag", "zeit_abend", "zeit_nacht"]
@export var start_phase: int = 1
@export var transition_time: float = 2.5
@export_group("Sonne")
@export var sun_colors: PackedColorArray = [Color(1, 0.82, 0.65), Color(1, 0.97, 0.9), Color(1, 0.62, 0.38), Color(0.45, 0.55, 0.95)]
@export var sun_energy: PackedFloat32Array = [0.95, 1.1, 0.9, 0.35]
@export var sun_pitch_deg: PackedFloat32Array = [-20.0, -55.0, -18.0, -50.0]
@export var ambient_energy: PackedFloat32Array = [0.8, 0.85, 0.75, 0.45]
@export_group("Himmel & Nebel")
@export var sky_top: PackedColorArray = [Color(0.45, 0.6, 0.95), Color(0.2, 0.48, 0.95), Color(0.35, 0.3, 0.7), Color(0.04, 0.06, 0.2)]
@export var sky_horizon: PackedColorArray = [Color(1, 0.85, 0.7), Color(0.7, 0.88, 1), Color(1, 0.6, 0.4), Color(0.15, 0.18, 0.38)]
@export var fog_colors: PackedColorArray = [Color(0.95, 0.85, 0.75), Color(0.7, 0.88, 1), Color(0.9, 0.6, 0.5), Color(0.12, 0.15, 0.32)]


func phase_count() -> int:
	return name_ids.size()
