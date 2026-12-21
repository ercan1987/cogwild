extends Node
## Hilfsszene: listet Animationen, Knochen-Ruhelagen und Dreiecke des Rusty-Modells (nur lokal).
func _ready() -> void:
	var scn: Node3D = (load("res://assets/models/chars/rusty_pip.glb") as PackedScene).instantiate() as Node3D
	add_child(scn)
	var ap: AnimationPlayer = scn.find_children("*", "AnimationPlayer", true, false)[0]
	print("ANIMS ", ap.get_animation_list())
	var sk: Skeleton3D = scn.find_children("*", "Skeleton3D", true, false)[0]
	print("SKEL_XFORM ", scn.global_transform.affine_inverse() * sk.global_transform)
	for b: String in ["head", "pip_head"]:
		print("REST ", b, " ", sk.get_bone_global_rest(sk.find_bone(b)))
	get_tree().quit()
