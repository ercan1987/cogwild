class_name BoneWobble
extends SkeletonModifier3D
## Federndes Nachschwingen für lose Körperteile (Schweif, Ohren, Hut, Rucksack, Schopf): Jeder genannte Knochen bekommt eine gedachte
## Spitze, die der animierten Spitze an einer Feder folgt. Beschleunigt, bremst, dreht oder landet die Figur, hängt die Spitze nach und
## schwingt aus. Die Animation bleibt erhalten, das Nachschwingen kommt obendrauf. Muss Kind des Skeleton3D sein (DuoLook hängt es um).

## Knochen in der Reihenfolge vom Körper nach außen (eine Kette oder einzelne Knochen).
@export var bones: PackedStringArray = []
## Federhärte: hoch = folgt straff, niedrig = schlabbert.
@export var stiffness: float = 140.0
## Dämpfung: hoch = schwingt kaum nach.
@export var damping: float = 10.0
## Größter Ausschlag gegenüber der Animation in Grad.
@export_range(0.0, 80.0) var max_angle_deg: float = 20.0
## Fahrtwind: So viele Sekunden hängt die Spitze der eigenen Bewegung hinterher (0 = nur bei Beschleunigung).
@export var drag: float = 0.0
## Fester Zeitschritt für Prüfbilder (0 = echte Zeit).
@export var time_step: float = 0.0
## Gedachte Länge eines Knochens ohne Kindknochen.
@export var tip_length: float = 0.2

var _index: PackedInt32Array = []
var _length: PackedFloat32Array = []
var _tip: PackedVector3Array = []
var _goal_before: PackedVector3Array = []
var _velocity: PackedVector3Array = []
var _fresh: bool = true


func _skeleton_changed(_old: Skeleton3D, new: Skeleton3D) -> void:
	_index.clear()
	_length.clear()
	if new == null:
		return
	for bone: String in bones:
		var i: int = new.find_bone(bone)
		if i < 0:
			push_warning("BoneWobble: Knochen fehlt: " + bone)
			continue
		var kids: PackedInt32Array = new.get_bone_children(i)
		_index.append(i)
		_length.append(new.get_bone_rest(kids[0]).origin.length() if kids.size() > 0 else tip_length)
	_tip.resize(_index.size())
	_goal_before.resize(_index.size())
	_velocity.resize(_index.size())
	_fresh = true


func _process_modification_with_delta(delta: float) -> void:
	var sk: Skeleton3D = get_skeleton()
	var dt: float = minf(time_step if time_step > 0.0 else delta, 0.05)
	if sk == null or dt <= 0.0:
		return
	var limit: float = deg_to_rad(max_angle_deg)
	for k: int in _index.size():
		var world: Transform3D = sk.global_transform * sk.get_bone_global_pose(_index[k])
		var goal: Vector3 = world * Vector3(0.0, _length[k], 0.0)
		if _fresh or goal.distance_to(_goal_before[k]) > 3.0:   # Start oder Sprung an einen anderen Ort: ohne Schwung übernehmen
			_tip[k] = goal
			_goal_before[k] = goal
			_velocity[k] = Vector3.ZERO
			continue
		var goal_velocity: Vector3 = (goal - _goal_before[k]) / dt
		_goal_before[k] = goal
		var target: Vector3 = goal - goal_velocity.limit_length(12.0) * drag
		_velocity[k] += ((target - _tip[k]) * stiffness - (_velocity[k] - goal_velocity) * damping) * dt
		_tip[k] += _velocity[k] * dt
		var along: Vector3 = (goal - world.origin).normalized()
		var swung: Vector3 = (_tip[k] - world.origin).normalized()
		var angle: float = along.angle_to(swung)
		if angle > limit and angle > 0.0001:
			swung = along.slerp(swung, limit / angle)
			_tip[k] = world.origin + swung * world.origin.distance_to(goal)
			_velocity[k] = goal_velocity + (_velocity[k] - goal_velocity) * 0.5
		if angle > 0.0005:
			world.basis = Basis(Quaternion(along, swung)) * world.basis
			sk.set_bone_global_pose(_index[k], sk.global_transform.affine_inverse() * world)
	_fresh = false
