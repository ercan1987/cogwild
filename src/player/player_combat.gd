class_name PlayerCombat
extends Node
## Trefferabfrage für Krallenhieb, Rolle, Picken und Bohrer-Stampfer.
## Ziele sind Knoten in der Gruppe "hittable" (Methode on_hit) bzw. "poundable" (on_pound).

var player: Player


## Trifft alle "hittable"-Knoten in Reichweite. dir = ZERO trifft rundum.
## already sammelt bereits getroffene Ziele, damit eine Attacke jedes Ziel nur einmal trifft.
func hit_targets(origin: Vector3, dir: Vector3, reach: float, already: Array[Node] = []) -> int:
	var count: int = 0
	for n: Node in get_tree().get_nodes_in_group("hittable"):
		if n in already or not n is Node3D:
			continue
		var to: Vector3 = target_point(n) - origin
		to.y *= 0.5
		var r: float = n.get("hit_radius") if n.get("hit_radius") != null else 0.5
		if to.length() - r > reach:
			continue
		if dir != Vector3.ZERO and to.normalized().dot(dir.normalized()) < 0.2:
			continue
		already.append(n)
		n.call("on_hit", player)
		count += 1
	if count > 0:
		player.hitstop_t = player.movement.hitstop_time
	return count


func pound_shockwave() -> void:
	var radius: float = player.movement.pound_radius
	for n: Node in get_tree().get_nodes_in_group("poundable"):
		if n is Node3D and target_point(n).distance_to(player.global_position) <= radius:
			n.call("on_pound", player)
	hit_targets(player.global_position + Vector3.UP * 0.5, Vector3.ZERO, radius)
	player.dust.restart()
	EventBus.camera_shake.emit(player.movement.pound_shake)


## Welche Art Angriff traf? "nut" (Muttern-Spucker), "ram" (Ramm-Faust), "torpedo",
## "pound" (Bohrer-Stampfer) oder "melee" (Krallenhieb, Rolle, Picken).
static func attack_kind(by: Node) -> StringName:
	if by == null:
		return &""
	if by.is_in_group(&"nut"):
		return &"nut"
	if by is Player:
		match (by as Player).state_machine.state_name():
			&"RamFist": return &"ram"
			&"Torpedo": return &"torpedo"
			&"GroundPound": return &"pound"
	return &"melee"


## Trefferpunkt eines Ziels: Ziele mit eigener Mitte (z. B. Zielscheibe) liefern hit_position().
static func target_point(n: Node) -> Vector3:
	return n.call(&"hit_position") if n.has_method(&"hit_position") else (n as Node3D).global_position
