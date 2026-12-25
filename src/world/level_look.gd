class_name LevelLook
extends Node
## Bildstimmung eines Levels je Fassung. Die Szene selbst trägt die PC-Fassung (Forward+): Umgebung und Sonne sind dort fertig
## abgestimmt (die Umgebung trägt dafür das Merkmal „fertiger_look“, damit das Autoload Device sie nicht überschreibt).
## Im Browser und auf dem Handy (Kompatibilitäts-Renderer) fehlen Umgebungsverdeckung und indirektes Licht – dort gleicht dieses
## Skript mit hellerem Umgebungslicht aus und hält die Schatten der Sonne kurz; auf Handys entfallen sie ganz.

@export var environment: WorldEnvironment
@export var sun: DirectionalLight3D
@export var simple_ambient_energy: float = 0.40
@export var simple_sun_energy: float = 0.68
@export var simple_saturation: float = 1.12
@export var simple_shadow_distance: float = 45.0


func _ready() -> void:
	if RenderingServer.get_current_rendering_method() == "forward_plus":
		return
	if environment and environment.environment:
		var env: Environment = environment.environment
		env.ambient_light_energy = simple_ambient_energy
		env.adjustment_saturation = simple_saturation
		env.ssao_enabled = false
		env.ssil_enabled = false
		env.glow_enabled = false
	if sun:
		sun.light_energy = simple_sun_energy
		sun.shadow_enabled = not Device.mobile
		sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
		sun.directional_shadow_max_distance = simple_shadow_distance
