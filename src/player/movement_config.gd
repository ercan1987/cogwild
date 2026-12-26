class_name MovementConfig
extends Resource
## Alle Bewegungswerte von Rusty & Pip. Abgeleitete Größen (Schwerkraft, Absprung,
## Beschleunigung) werden aus Höhe und Zeit berechnet – im Inspector live justierbar.

@export_group("Laufen")
@export var sneak_speed: float = 2.5
@export var run_speed: float = 7.5
@export var accel_time: float = 0.18
@export var decel_time: float = 0.12
@export var turn_rate: float = 14.0
@export_range(0.0, 1.0) var stick_deadzone: float = 0.15
@export_range(0.0, 1.0) var air_control: float = 0.65
## Abbremsen in der Luft ohne Eingabe (m/s²) – erhält Schwung, z. B. den Salto-Impuls.
@export var air_drag: float = 1.0

@export_group("Wende-Rutscher")
@export var skid_angle_deg: float = 150.0
@export var skid_min_speed: float = 5.5
@export var skid_time: float = 0.18
## Antritt nach dem Wende-Rutscher: Anteil des Zieltempos, mit dem es sofort in die neue Richtung geht.
@export_range(0.0, 1.0) var skid_push: float = 0.65
## Lenken im Bogen: so schnell dreht die Laufrichtung zur Eingabe (1/s), ohne dabei Tempo zu verlieren; darunter (m/s) wird direkt beschleunigt.
@export var steer_rate: float = 13.0
@export var steer_min_speed: float = 1.5

@export_group("Hänge")
@export var max_floor_angle_deg: float = 45.0

@export_group("Sprung")
@export var jump_height: float = 2.2
@export var time_to_apex: float = 0.36
@export var fall_gravity_multiplier: float = 1.6
@export var jump_cut_factor: float = 0.45
@export var min_jump_hold: float = 0.075
@export var apex_threshold: float = 1.5
@export var apex_gravity_factor: float = 0.75
@export var max_fall_speed: float = 40.0

@export_group("Gnaden-Zeiten")
@export var coyote_time: float = 0.10
@export var jump_buffer: float = 0.12
@export var ledge_assist_height: float = 0.40

@export_group("Flattern")
@export var flutter_duration: float = 1.0
@export var flutter_rise_height: float = 0.6
@export var flutter_rise_time: float = 0.25
@export var flutter_sink_speed: float = 1.5

@export_group("Fliegen")
## Fähigkeit "flight": Odette packt Marlos Hände mit den Krallen und trägt ihn. Springen halten = steigen, loslassen = sinken.
@export var flight_climb_speed: float = 7.0
@export var flight_sink_speed: float = 2.2
@export var flight_speed: float = 9.0
@export var flight_accel: float = 18.0
@export var flight_vertical_accel: float = 24.0
@export var flight_turn_rate: float = 7.0
## Flügelschläge je Sekunde (wie in der Animation "Fly") und wie stark das Steigen in ihrem Takt pulsiert (0..1).
@export var flight_flap_rate: float = 2.5
@export var flight_flap_kick: float = 0.35
## Pendeln unter Odette: Vorlage bei vollem Tempo, größte Schräglage in Kurven (Grad), Schräglage je (rad/s Drehung × m/s Tempo),
## wie schnell die Lage folgt und in welcher Höhe über der Körpermitte der Drehpunkt liegt (dort hängt Marlo an ihr).
@export var flight_lean_deg: float = 12.0
@export var flight_bank_deg: float = 24.0
@export var flight_bank_per_turn: float = 0.05
@export var flight_tilt_follow: float = 4.5
@export var flight_pivot_height: float = 1.45
## Längste Flugdauer in Sekunden; 0 = unbegrenzt (jede Höhe erreichbar).
@export var flight_time_limit: float = 0.0

@export_group("Salto")
@export var salto_height: float = 5.0
@export var salto_forward_distance: float = 1.5

@export_group("Krallenhieb")
@export var claw_duration: float = 0.35
@export var claw_range: float = 1.6
## Schlagfolge: Wer rechtzeitig wieder drückt, hängt den nächsten Hieb an – Pranke rechts, Pranke links, Tritt, Riesenfaust.
## Je Hieb: Dauer (s), Reichweite (m), Schwung nach vorn (m/s) und wie stark der schlagende Arm oder das Bein anschwillt. Der
## Wert gilt je Knochen und wirkt dreimal hintereinander (Oberarm, Unterarm, Hand): 1,35 heißt Hand etwa 2,5-fach.
@export var combo_durations: Array[float] = [0.57, 0.57, 0.57, 0.80]
@export var combo_ranges: Array[float] = [1.6, 1.6, 1.9, 2.3]
@export var combo_lunge: Array[float] = [1.5, 1.5, 2.6, 4.2]
@export var combo_swell: Array[float] = [1.35, 1.35, 1.38, 1.46]
## Ab diesem Anteil der Dauer darf der nächste Hieb beginnen.
@export_range(0.3, 1.0) var combo_chain_at: float = 0.66
## In diesem Abschnitt der Dauer trifft der Hieb (davor wird ausgeholt).
@export_range(0.0, 1.0) var combo_hit_from: float = 0.38
@export_range(0.0, 1.0) var combo_hit_to: float = 0.72
## So groß wird Odette, wenn sie zuschlägt (Picken, Bohrer-Stampfer) oder trägt (Flattern).
@export var odette_peck_scale: float = 2.1
@export var odette_pound_scale: float = 1.9
@export var odette_flutter_scale: float = 1.7
@export var hitstop_time: float = 0.04

@export_group("Rolle")
@export var roll_duration: float = 0.60
@export var roll_speed: float = 11.0
@export var roll_min_entry_speed: float = 5.5

@export_group("Picken")
@export var peck_duration: float = 0.30
@export var peck_range: float = 1.4

@export_group("Bohrer-Stampfer")
@export var pound_spin_time: float = 0.30
@export var pound_speed: float = 30.0
@export var pound_radius: float = 2.5
@export var pound_recover_time: float = 0.42
## Einschlag: so lange steht die Figur wie eingefroren (Wucht), so stark wackelt die Kamera.
@export var pound_hitstop: float = 0.08
@export var pound_shake: float = 0.65

@export_group("Schwimmen & Tauchen")
@export var swim_depth: float = 1.1          ## ab dieser Wassertiefe (Füße unter Oberfläche) wird geschwommen
@export var swim_float_depth: float = 0.95   ## so tief liegt Rusty beim Oberflächen-Schwimmen
@export var swim_speed: float = 4.0
@export var dive_speed: float = 4.5
@export var dive_vertical_speed: float = 3.5
@export var swim_jump_out: float = 11.0      ## Absprung aus dem Wasser (m/s nach oben)
@export var torpedo_duration: float = 0.45
@export var torpedo_speed: float = 12.0
@export var torpedo_pitch_deg: float = 77.0       ## so weit kippt der Körper nach vorn (90 = waagerecht)
@export var torpedo_spin: float = 25.0            ## Drehung um die Längsachse (rad/s)
@export var air_time: float = 12.0           ## Luftvorrat unter Wasser in Sekunden
@export var drown_interval: float = 2.0      ## ohne Luft: alle x Sekunden 1 Segment Abzug

@export_group("Klettern, Rutschen, Seilrutsche, Sprungpolster")
@export var climb_speed: float = 3.2              ## m/s hoch/runter
@export var climb_turn_speed: float = 2.4         ## rad/s um den Stamm
@export var climb_jump_off_speed: float = 6.0     ## Absprung weg vom Stamm (m/s)
@export var climb_regrab_time: float = 0.45       ## so lange nach dem Absprung nicht wieder festhalten
@export var slide_accel: float = 22.0
@export var slide_max_speed: float = 17.0
@export var slide_steer: float = 6.0
@export var zipline_speed: float = 14.0
@export var zipline_accel: float = 10.0
@export var zipline_hang: float = 1.9             ## Abstand Seil -> Rustys Füße
@export var bounce_height: float = 6.0            ## Sprungpolster ohne Taste
@export var bounce_height_held: float = 9.5       ## Sprungpolster mit gehaltener Sprungtaste

@export_group("Ramm-Faust (Bruno)")
@export var ram_duration: float = 0.45
@export var ram_hit_time: float = 0.18
@export var ram_range: float = 1.9
@export var ram_lunge_speed: float = 6.0


## Schwerkraft beim Steigen: g = 2h / t²  (2,2 m, 0,36 s → ≈ 33,95 m/s²)
func gravity_up() -> float:
	return 2.0 * jump_height / (time_to_apex * time_to_apex)


## Schwerkraft beim Fallen (≈ 54,32 m/s²)
func gravity_down() -> float:
	return gravity_up() * fall_gravity_multiplier


## Absprunggeschwindigkeit: v = 2h / t  (≈ 12,22 m/s)
func jump_velocity() -> float:
	return 2.0 * jump_height / time_to_apex


## Salto: v = √(2·g·h)  (5,0 m → ≈ 18,43 m/s)
func salto_velocity() -> float:
	return sqrt(2.0 * gravity_up() * salto_height)


## Vorwärtsgeschwindigkeit, damit der Salto über seine Flugzeit 1,5 m zurücklegt.
func salto_forward_speed() -> float:
	var t_up: float = salto_velocity() / gravity_up()
	var t_down: float = sqrt(2.0 * salto_height / gravity_down())
	return salto_forward_distance / (t_up + t_down)


func flutter_rise_speed() -> float:
	return flutter_rise_height / flutter_rise_time


func ground_accel() -> float:
	return run_speed / accel_time


func ground_decel() -> float:
	return run_speed / decel_time


## Zielgeschwindigkeit für einen analogen Stick-Ausschlag (0…1).
func speed_for_input(amount: float) -> float:
	if amount <= stick_deadzone:
		return 0.0
	var t: float = clampf((amount - stick_deadzone) / (1.0 - stick_deadzone), 0.0, 1.0)
	return lerpf(sneak_speed, run_speed, t)
