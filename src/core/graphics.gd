extends Node
## Autoload "Graphics": die gewählte Qualitätsstufe der Grafik (GraphicsPreset). Entscheidet, was vorher allein der Renderer
## entschied: volle oder ausgedünnte Modelle, wie weit die Welt ausgearbeitet ist, wie viele Pflanzen stehen, Schatten, Kantenglättung.
## Gespeichert in user://settings.cfg. Zum Testen ohne Menü: im Browser ?grafik=0…3, sonst das Argument grafik=0…3.
## Das Budget der sparsamen Fassung (CLAUDE.md) gilt für Stufe 0.

signal changed

const FILE: String = "user://settings.cfg"
const PRESETS: PackedStringArray = ["res://resources/graphics/sparsam.tres", "res://resources/graphics/mittel.tres",
		"res://resources/graphics/hoch.tres", "res://resources/graphics/ultra.tres"]
const SHADOW_FAR: PackedFloat32Array = [0.0, 80.0, 140.0]
## Daran erkennt man, ob ein Build die vollen Modelle und den vollen Pflanzensatz enthält (der Web-Build lässt die vollen Modelle
## weg: Die Datei wäre für die Testseite zu groß).
const FULL_MODEL: String = "res://assets/models/berg/bauten.glb"
const FULL_PLANTS: String = "res://assets/models/berg/streuung.glb"

var level: int = 0
var preset: GraphicsPreset
var scale_3d: float = 1.0      ## 3D-Auflösung (0 = automatisch auf Handys, siehe Device)
var show_fps: bool = false


func _enter_tree() -> void:
	var cfg: ConfigFile = ConfigFile.new()
	cfg.load(FILE)
	level = int(cfg.get_value("grafik", "stufe", 2 if forward() else 0))
	scale_3d = float(cfg.get_value("grafik", "aufloesung", 0.0))
	show_fps = bool(cfg.get_value("grafik", "bildrate", false))
	var wish: String = ""
	if OS.has_feature("web"):
		wish = str(JavaScriptBridge.eval("new URLSearchParams(location.search).get('grafik') || ''", true))
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("grafik="):
			wish = a.trim_prefix("grafik=")
	if wish.is_valid_int():
		level = int(wish)
	_use(level)
	get_tree().node_added.connect(_upgrade)


func _ready() -> void:
	apply()


func forward() -> bool:
	return RenderingServer.get_current_rendering_method() == "forward_plus"


func simple() -> bool:
	return not preset.full_models


func detail(distance_full: float, distance_simple: float) -> float:
	return (distance_simple if simple() else distance_full) * preset.detail_range


## Stufe wählen und speichern. Modelle und Pflanzen wechseln erst, wenn das Level neu lädt.
func choose(new_level: int, new_scale: float, fps: bool) -> void:
	_use(new_level)
	scale_3d = new_scale
	show_fps = fps
	var cfg: ConfigFile = ConfigFile.new()
	cfg.set_value("grafik", "stufe", level)
	cfg.set_value("grafik", "aufloesung", scale_3d)
	cfg.set_value("grafik", "bildrate", show_fps)
	cfg.save(FILE)
	apply()
	changed.emit()


func apply() -> void:
	var vp: Viewport = get_tree().root
	vp.msaa_3d = preset.msaa as Viewport.MSAA
	if scale_3d > 0.0:
		vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
		vp.scaling_3d_scale = scale_3d


## Gibt es die Stufe in diesem Build? (Im Browser-Test fehlen die vollen Modelle.)
func available(which: int) -> bool:
	var p: GraphicsPreset = load(PRESETS[which]) as GraphicsPreset
	return (not p.full_models or ResourceLoader.exists(FULL_MODEL)) and (not p.full_plants or ResourceLoader.exists(FULL_PLANTS))


func _use(new_level: int) -> void:
	level = clampi(new_level, 0, PRESETS.size() - 1)
	while level > 0 and not available(level):
		level -= 1
	preset = load(PRESETS[level]) as GraphicsPreset


## Forward+ (PC, Konsolen): Umgebung und Sonne beim Laden einer Szene nach der Stufe einstellen – die Level bleiben für alle gleich.
## Im Kompatibilitäts-Renderer stellt LevelLook das Bild ein.
func _upgrade(n: Node) -> void:
	if not forward():
		return
	if n is WorldEnvironment:
		var env: Environment = (n as WorldEnvironment).environment
		if env and not env.has_meta(&"fertiger_look"):   # Szenen mit fertig abgestimmtem Bild (LevelLook) bleiben, wie sie sind
			env.ssao_enabled = preset.post
			env.ssao_radius = 1.2
			env.ssao_intensity = 1.6
			env.ssil_enabled = preset.indirect
			env.glow_enabled = preset.post
			env.glow_intensity = 0.6
			env.glow_bloom = 0.08
			if not env.has_meta(&"eigener_look"):   # Szenen mit eigener Farbstimmung behalten ihr Tonemapping
				env.tonemap_mode = Environment.TONE_MAPPER_AGX
	elif n is DirectionalLight3D:
		var sun: DirectionalLight3D = n as DirectionalLight3D
		sun.shadow_enabled = preset.shadows > 0
		sun.shadow_blur = 1.5
		sun.directional_shadow_max_distance = SHADOW_FAR[preset.shadows]
