class_name LimbPump
extends SkeletonModifier3D
## Lässt einzelne Knochen kurz anschwellen (Comic-Schlag): Faust, Fuß oder die ganze Odette. Wirkt nach der Animation obendrauf
## und klingt von selbst wieder ab.

var _jobs: Array[Dictionary] = []


## names = Knochen (liegen sie hintereinander, vervielfacht sich die Wirkung), peak = größte Streckung, seconds = Dauer,
## delay = Sekunden, bis es losgeht (zum Ausholen).
func pump(names: Array, peak: float, seconds: float, delay: float = 0.0) -> void:
	var ids: PackedInt32Array = PackedInt32Array()
	for n: StringName in names:
		var i: int = get_skeleton().find_bone(n)
		if i >= 0:
			ids.append(i)
	_jobs.append({"ids": ids, "peak": peak, "t": -maxf(delay, 0.0), "dur": maxf(seconds, 0.05)})


func _process(delta: float) -> void:
	for job: Dictionary in _jobs:
		job["t"] += delta
	_jobs = _jobs.filter(func(job: Dictionary) -> bool: return job["t"] < job["dur"])


func _process_modification() -> void:
	var skeleton: Skeleton3D = get_skeleton()
	for job: Dictionary in _jobs:
		var k: float = maxf(float(job["t"]), 0.0) / float(job["dur"])
		var s: float = 1.0 + (float(job["peak"]) - 1.0) * smoothstep(0.0, 0.16, k) * (1.0 - smoothstep(0.6, 1.0, k))
		for i: int in job["ids"]:
			skeleton.set_bone_pose_scale(i, skeleton.get_bone_pose_scale(i) * s)
