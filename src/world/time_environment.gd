class_name TimeEnvironment
extends Node
## Färbt Sonne, Himmel, Umgebungslicht und Nebel passend zur Tageszeit (weicher Übergang).

@export var environment: NodePath
@export var sun: NodePath

var _tween: Tween


func _ready() -> void:
	add_to_group(&"time_environment")
	EventBus.world_time_changed.connect(_apply.bind(true))
	_apply(WorldClock.phase, false)


func _apply(phase: int, smooth: bool) -> void:
	var cfg: TimeOfDayConfig = WorldClock.config
	var we: WorldEnvironment = get_node_or_null(environment) as WorldEnvironment
	var light: DirectionalLight3D = get_node_or_null(sun) as DirectionalLight3D
	if we == null or light == null:
		return
	var env: Environment = we.environment
	var sky: ProceduralSkyMaterial = env.sky.sky_material as ProceduralSkyMaterial if env.sky else null
	if _tween:
		_tween.kill()
	var time: float = cfg.transition_time if smooth else 0.0
	_tween = create_tween().set_parallel().set_trans(Tween.TRANS_SINE)
	_tween.tween_property(light, "light_color", cfg.sun_colors[phase], time)
	_tween.tween_property(light, "light_energy", cfg.sun_energy[phase], time)
	_tween.tween_property(light, "rotation_degrees:x", cfg.sun_pitch_deg[phase], time)
	_tween.tween_property(env, "ambient_light_energy", cfg.ambient_energy[phase], time)
	_tween.tween_property(env, "fog_light_color", cfg.fog_colors[phase], time)
	if sky:
		_tween.tween_property(sky, "sky_top_color", cfg.sky_top[phase], time)
		_tween.tween_property(sky, "sky_horizon_color", cfg.sky_horizon[phase], time)
		_tween.tween_property(sky, "ground_horizon_color", cfg.sky_horizon[phase], time)
