extends Node
## Autoload "Device": Leistungsprofil für Handys/Tablets. Handys rendern im Browser sonst mit voller
## Geräte-Auflösung (z. B. 2532 × 1170) – das kostet ein Vielfaches und macht jede Eingabe zäh.
## Auf Mobilgeräten: 3D-Auflösung passend skaliert (Oberfläche bleibt scharf), kein MSAA, 60 Bilder/s
## als Obergrenze und dynamische Auflösung: fällt die Bildrate, sinkt die 3D-Auflösung, sonst steigt sie.
## PC (Forward+-Renderer): volle Qualität – weiche Schatten der Sonne, Umgebungsverdeckung (SSAO), indirektes Licht
## (SSIL), Leuchten (Glow), MSAA 4×. Browser und Handy nutzen den Kompatibilitäts-Renderer als vereinfachte Fassung.
## URL-Zusätze im Browser: ?hd = volle Auflösung, ?fps = Bildrate anzeigen.

@export var target_height: float = 720.0    ## gewünschte 3D-Pixelhöhe auf Mobilgeräten
@export var min_scale: float = 0.4
@export var max_scale: float = 0.9
@export var low_fps: float = 48.0
@export var high_fps: float = 58.0
@export var check_every: float = 1.5

var mobile: bool = false
var high: bool = false   ## PC-Qualität (Forward+)
var dynamic: bool = true
var _t: float = 0.0
var _fps_label: Label


func _ready() -> void:
	var query: String = ""
	if OS.has_feature("web"):
		query = str(JavaScriptBridge.eval("location.search", true))
	if TouchControls.is_mobile() and not query.contains("hd"):
		apply_mobile()
	if query.contains("fps") or OS.get_cmdline_user_args().has("--fps"):
		_show_fps()
	high = RenderingServer.get_current_rendering_method() == "forward_plus"
	if high:
		get_tree().root.msaa_3d = Viewport.MSAA_4X
		get_tree().node_added.connect(_upgrade)


## PC-Fassung: Umgebung und Sonne beim Laden einer Szene aufwerten (die Level bleiben für alle Fassungen gleich).
func _upgrade(n: Node) -> void:
	if n is WorldEnvironment:
		var env: Environment = (n as WorldEnvironment).environment
		if env and not env.has_meta(&"fertiger_look"):   # Szenen mit fertig abgestimmtem Bild (LevelLook) bleiben, wie sie sind
			env.ssao_enabled = true
			env.ssao_radius = 1.2
			env.ssao_intensity = 1.6
			env.ssil_enabled = true
			env.glow_enabled = true
			env.glow_intensity = 0.6
			env.glow_bloom = 0.08
			if not env.has_meta(&"eigener_look"):   # Szenen mit eigener Farbstimmung behalten ihr Tonemapping
				env.tonemap_mode = Environment.TONE_MAPPER_AGX
	elif n is DirectionalLight3D:
		var sun: DirectionalLight3D = n as DirectionalLight3D
		sun.shadow_enabled = true
		sun.shadow_blur = 1.5
		sun.directional_shadow_max_distance = 80.0


func apply_mobile() -> void:
	mobile = true
	Engine.max_fps = 60
	var vp: Viewport = get_tree().root
	vp.msaa_3d = Viewport.MSAA_DISABLED
	vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
	var h: float = float(DisplayServer.window_get_size().y)
	vp.scaling_3d_scale = clampf(target_height / maxf(h, 1.0), min_scale, max_scale)


func _process(delta: float) -> void:
	if _fps_label:
		_fps_label.text = "%d fps  3D %.0f%%" % [Engine.get_frames_per_second(), get_tree().root.scaling_3d_scale * 100.0]
	if not mobile or not dynamic:
		return
	_t += delta
	if _t < check_every:
		return
	_t = 0.0
	var vp: Viewport = get_tree().root
	var fps: float = Engine.get_frames_per_second()
	if fps < low_fps:
		vp.scaling_3d_scale = maxf(min_scale, vp.scaling_3d_scale - 0.08)
	elif fps > high_fps:
		vp.scaling_3d_scale = minf(max_scale, vp.scaling_3d_scale + 0.04)


func _show_fps() -> void:
	var layer: CanvasLayer = CanvasLayer.new()
	layer.layer = 100
	_fps_label = Label.new()
	_fps_label.position = Vector2(8, 4)
	_fps_label.add_theme_color_override(&"font_color", Color(1, 1, 0.6))
	_fps_label.add_theme_constant_override(&"outline_size", 6)
	layer.add_child(_fps_label)
	add_child(layer)
