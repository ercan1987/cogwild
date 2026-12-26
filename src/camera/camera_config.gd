class_name CameraConfig
extends Resource
## Alle Kamerawerte. Im Inspector live justierbar.

@export_group("Standard-Offset")
@export var distance: float = 9.0
## Abstand, wenn die Kamera Pip allein folgt (enge Röhren).
@export var focus_distance: float = 3.6
@export var pivot_height: float = 2.2
@export var pitch_deg: float = 12.0
@export var look_ahead: float = 1.5
@export var look_ahead_smoothing: float = 3.0
@export var fov: float = 60.0
## Bei Tempo weitet sich der Blick leicht: um so viele Grad zwischen diesen beiden Geschwindigkeiten (m/s).
@export var speed_fov_deg: float = 5.0
@export var speed_fov_from: float = 5.0
@export var speed_fov_to: float = 11.0

## Im Flug (Odette trägt Marlo) rückt die Kamera um so viele Meter weiter weg, damit beide samt Flügeln ins Bild passen.
@export var flight_extra_distance: float = 3.0
@export var flight_extra_pitch_deg: float = 6.0

@export_group("Nachführen")
@export var follow_xz_speed: float = 10.0
@export var land_follow_speed: float = 6.0
@export var freeze_up_limit: float = 4.0
@export var freeze_down_limit: float = 3.5
@export var clamp_follow_speed: float = 8.0

@export_group("Drehen")
@export var snap_step_deg: float = 45.0
@export var snap_speed: float = 10.0
@export var mouse_sensitivity: float = 0.25
@export var stick_speed_deg: float = 140.0
@export var auto_follow_max_deg: float = 60.0
@export var auto_follow_delay: float = 0.5
## Danach setzt das Mitdrehen weich ein (Sekunden bis zur vollen Stärke).
@export var auto_follow_ease: float = 0.8
@export var auto_follow_min_speed: float = 1.0
@export var pitch_min_deg: float = -10.0
@export var pitch_max_deg: float = 65.0

@export_group("Hindernisse")
@export var spring_margin: float = 0.3
@export var collision_radius: float = 0.3
@export_range(0.0, 1.0) var occluder_transparency: float = 0.65

@export_group("Kamerazonen")
@export var zone_blend_speed: float = 3.0

@export_group("Ego-Blick")
@export var first_person_eye_height: float = 1.4
@export var first_person_fov: float = 70.0

@export_group("Wackeln")
@export var shake_decay: float = 3.0
