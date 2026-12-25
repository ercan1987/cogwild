@tool
class_name DuoLook
extends Node3D
## Das Spiel-Duo: Marlo mit Odette im Rucksack. Holt das Modell als Kind „Modell“ (PC: helden.glb, Browser und Handy: das
## ausgedünnte helden_leicht.glb) und hängt die BoneWobble-Kinder (Nachschwingen) ans Skelett. Die Mimik kommt aus den Animationen:
## Vier Steuerknochen (ctl_mouth, ctl_beak, ctl_lid, ctl_olid) geben vor, wie weit Marlos Mund, Odettes Schnabel und die Lider der
## beiden offen sind; dazu blinzeln beide von selbst, jeder in seinem Takt. Die Körper bewegt der AnimationPlayer des Modells.

const SHAPES: Dictionary[StringName, Array] = {&"Mund_zu": ["Marlo_Fell", "Marlo_Mund"], &"Schnabel_auf": ["Odette_Fell", "Odette_Mund"]}
## Die Lider schließen in Stufen (tools/blender/marlo/lids.py): Zwischen benachbarten Stufen wird überblendet.
const LID_MESHES: Array[String] = ["Marlo_Lider", "Odette_Lider"]
const LID_STEPS: Array[StringName] = [&"Lid_1", &"Lid_2", &"Lid_3", &"Lid_zu"]
const CONTROLS: Array[StringName] = [&"ctl_mouth", &"ctl_beak", &"ctl_lid", &"ctl_olid"]
const CONTROL_PATH: float = 0.1   ## Weg eines Steuerknochens bei Wert 1 (tools/blender/helden/anims.py)
## Netze mit Formschlüssel bleiben auf jede Entfernung in voller Auflösung: Die sparsamen Fernstufen (LOD) rechnet Godot aus der
## Grundform, und die Lider liegen dort zusammengeschoben – vereinfacht schneiden sie beim Schließen durch den Augapfel.
const SHAPE_LOD_BIAS: float = 100.0

## Marlos Mund: 0 = geschlossen, 1 = weit offen (wie gezeichnet). Im Spiel überschreibt die Animation den Wert.
@export_range(0.0, 1.0) var mouth_open: float = 0.2:
	set(value):
		mouth_open = clampf(value, 0.0, 1.0)
		_show(&"Mund_zu", 1.0 - mouth_open)
## Odettes Schnabel: 0 = geschlossen, 1 = weit offen.
@export_range(0.0, 1.0) var beak_open: float = 0.0:
	set(value):
		beak_open = clampf(value, 0.0, 1.0)
		_show(&"Schnabel_auf", beak_open)
## Marlos Lider: 0 = offen, 1 = geschlossen.
@export_range(0.0, 1.0) var lids_closed: float = 0.0:
	set(value):
		lids_closed = clampf(value, 0.0, 1.0)
		_show_lids(0, lids_closed)
## Odettes Lider: 0 = offen, 1 = geschlossen.
@export_range(0.0, 1.0) var odette_lids_closed: float = 0.0:
	set(value):
		odette_lids_closed = clampf(value, 0.0, 1.0)
		_show_lids(1, odette_lids_closed)
@export var feather: ShaderMaterial
@export_file("*.glb") var model_pc: String = "res://assets/models/helden/helden.glb"
## Gleiche Knochen, Netznamen und Animationen, rund ein Viertel der Dreiecke (tools/blender/helden/light.py).
@export_file("*.glb") var model_simple: String = "res://assets/models/helden/helden_leicht.glb"
## Blinzeln: Pause zwischen zwei Lidschlägen in Sekunden (zufällig zwischen x und y) und Dauer eines Lidschlags.
@export var blink_pause: Vector2 = Vector2(1.6, 4.8)
@export var blink_time: float = 0.16
## Sprechen im Dialog: Wer unter diesen Namen spricht, bewegt Mund bzw. Schnabel (bis die Texte umbenannt sind, auch die alten Namen).
@export var marlo_names: PackedStringArray = ["Marlo", "Rusty"]
@export var odette_names: PackedStringArray = ["Odette", "Pip"]
@export var talk_time: float = 1.8

var _skeleton: Skeleton3D
var _control: PackedInt32Array = []
var _meshes: Dictionary[StringName, Array] = {}
var _lids: Array[MeshInstance3D] = []
var _lid_index: Array[PackedInt32Array] = []
var _blink_wait: PackedFloat32Array = [2.0, 3.1]   # je Figur: Zeit bis zum nächsten Lidschlag ...
var _blink_left: PackedFloat32Array = [0.0, 0.0]   # ... und Rest des laufenden
var _talker: int = -1      # 0 = Marlo spricht, 1 = Odette
var _talk_left: float = 0.0


func _enter_tree() -> void:
	if not has_node(^"Modell"):
		var model: Node3D = (load(model_simple if _simple() else model_pc) as PackedScene).instantiate() as Node3D
		model.name = "Modell"
		add_child(model)   # ohne Besitzer: wird nicht in die Szene gespeichert
	_skeleton = get_node(^"Modell").find_children("*", "Skeleton3D", true, false).front() as Skeleton3D
	if Engine.is_editor_hint() or _skeleton == null:
		return
	for child: Node in get_children():   # das Nachschwingen arbeitet nur als Kind des Skeletts
		if child is BoneWobble:
			remove_child(child)
			_skeleton.add_child(child)


func _ready() -> void:
	if feather and _simple():
		feather.set_shader_parameter(&"light_scale", 0.75)
	_control.clear()
	for bone: StringName in CONTROLS:
		_control.append(_skeleton.find_bone(bone) if _skeleton else -1)
	for shape: StringName in SHAPES:
		_meshes[shape] = []
		for part: String in SHAPES[shape]:
			var mesh: MeshInstance3D = find_child(part, true, false) as MeshInstance3D
			var index: int = mesh.find_blend_shape_by_name(shape) if mesh else -1
			if index >= 0:
				_meshes[shape].append([mesh, index])
				mesh.lod_bias = SHAPE_LOD_BIAS
	_lids.clear()
	_lid_index.clear()
	for part: String in LID_MESHES:
		var lid: MeshInstance3D = find_child(part, true, false) as MeshInstance3D
		var index: PackedInt32Array = []
		if lid:
			lid.lod_bias = SHAPE_LOD_BIAS
			for step: StringName in LID_STEPS:
				index.append(lid.find_blend_shape_by_name(step))
		_lids.append(lid)
		_lid_index.append(index)
	_show(&"Mund_zu", 1.0 - mouth_open)
	_show(&"Schnabel_auf", beak_open)
	_show_lids(0, lids_closed)
	_show_lids(1, odette_lids_closed)
	if not Engine.is_editor_hint():
		EventBus.dialogue_line_shown.connect(_on_line_shown)
		EventBus.dialogue_finished.connect(func(_source: Node) -> void: _talk_left = 0.0)


func _on_line_shown(speaker: String) -> void:
	_talker = 0 if speaker in marlo_names else (1 if speaker in odette_names else -1)
	_talk_left = talk_time if _talker >= 0 else 0.0


func _process(delta: float) -> void:
	if Engine.is_editor_hint() or _skeleton == null:
		return
	_talk_left = maxf(_talk_left - delta, 0.0)
	var talk: float = 0.0 if _talk_left <= 0.0 else 0.25 + 0.3 * absf(sin(_talk_left * 15.0)) + 0.2 * absf(sin(_talk_left * 23.0))   # Mund klappt beim Sprechen
	mouth_open = maxf(_control_value(0), talk if _talker == 0 else 0.0)
	beak_open = maxf(_control_value(1), talk if _talker == 1 else 0.0)
	lids_closed = maxf(_control_value(2), _blink(0, delta))
	odette_lids_closed = maxf(_control_value(3), _blink(1, delta))


## Lidschlag einer Figur (0 = Marlo, 1 = Odette) weiterzählen: 0..1, schnell zu und etwas langsamer wieder auf.
func _blink(who: int, delta: float) -> float:
	_blink_wait[who] -= delta
	if _blink_wait[who] <= 0.0:
		_blink_wait[who] = randf_range(blink_pause.x, blink_pause.y)
		_blink_left[who] = blink_time
	_blink_left[who] = maxf(_blink_left[who] - delta, 0.0)
	if _blink_left[who] <= 0.0:
		return 0.0
	var k: float = 1.0 - _blink_left[who] / blink_time
	return k / 0.35 if k < 0.35 else 1.0 - (k - 0.35) / 0.65


## Alle Federn des Nachschwingens mit festem Zeitschritt rechnen (Prüfbilder) und das Blinzeln abstellen.
func freeze_time(step: float) -> void:
	blink_pause = Vector2(1.0e6, 1.0e6)
	_blink_wait.fill(1.0e6)
	for child: Node in _skeleton.get_children():
		if child is BoneWobble:
			(child as BoneWobble).time_step = step


func _control_value(which: int) -> float:
	var bone: int = _control[which] if which < _control.size() else -1
	if bone < 0:
		return 0.0
	return clampf((_skeleton.get_bone_pose_position(bone) - _skeleton.get_bone_rest(bone).origin).length() / CONTROL_PATH, 0.0, 1.0)


func _simple() -> bool:
	return not Engine.is_editor_hint() and RenderingServer.get_current_rendering_method() != "forward_plus"


func _show_lids(who: int, closed: float) -> void:
	if who >= _lids.size() or _lids[who] == null:
		return
	var index: PackedInt32Array = _lid_index[who]
	var at: float = closed * float(index.size())   # 0 = offen, 1 = erste Stufe ganz, ... Anzahl = zu
	for i: int in index.size():
		if index[i] >= 0:
			_lids[who].set_blend_shape_value(index[i], clampf(1.0 - absf(at - float(i + 1)), 0.0, 1.0))


func _show(shape: StringName, value: float) -> void:
	for entry: Array in _meshes.get(shape, []):
		(entry[0] as MeshInstance3D).set_blend_shape_value(entry[1], value)
