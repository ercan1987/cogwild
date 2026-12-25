class_name CogPickups
extends Node3D
## Macht aus den Zahnrad-Netzen eines Modells echte Sammelobjekte: An jeder Stelle entsteht ein Collectible (Schraube) mit dem
## großen Gold-Zahnrad als Aussehen – leuchtend, mit dunkler Kontur und Strahlenschein, damit es sich vor der Landschaft abhebt.

@export var model: NodePath
@export var prefix: String = "Zahnrad"
@export var pickup: PackedScene
## Material des Zahnrads (mit der Kontur als zweiter Lage) und des Strahlenscheins.
@export var material: Material
@export var glow: Material
@export var size: float = 1.6
@export var glow_size: float = 2.6
## Vereinfachte Fassung: Die dunkle Kontur wird nur bis zu dieser Entfernung gezeichnet (weiter weg ist sie kleiner als ein
## Bildpunkt und kostet nur einen Zeichenaufruf je Rad).
@export var outline_range: float = 26.0


func _ready() -> void:
	var root: Node = get_node_or_null(model)
	if root == null or pickup == null:
		return
	var simple: bool = RenderingServer.get_current_rendering_method() != "forward_plus"
	var disc: QuadMesh = QuadMesh.new()
	disc.size = Vector2(glow_size, glow_size)
	var body: Material = material
	var line: Material = null
	if simple and material and material.next_pass:      # Kontur als eigenes Netz mit Sichtweite statt als zweite Lage des Materials
		line = material.next_pass
		body = material.duplicate() as Material
		body.next_pass = null
	for child: Node in root.get_children():
		if not (child is MeshInstance3D and String(child.name).begins_with(prefix)):
			continue
		var item: Node3D = pickup.instantiate() as Node3D
		var visual: Node3D = item.get_node(^"Visual") as Node3D
		for old: Node in visual.get_children():
			old.free()
		var cog: MeshInstance3D = MeshInstance3D.new()
		cog.mesh = (child as MeshInstance3D).mesh
		cog.material_override = body
		cog.scale = Vector3.ONE * size
		cog.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		visual.add_child(cog)
		if line:
			var rim: MeshInstance3D = MeshInstance3D.new()
			rim.mesh = cog.mesh
			rim.material_override = line
			rim.scale = cog.scale
			rim.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			rim.visibility_range_end = outline_range
			visual.add_child(rim)
		if not simple:      # der Strahlenschein braucht das Glühen des PC-Renderers; im Browser spart er einen Zeichenaufruf je Rad
			var halo: MeshInstance3D = MeshInstance3D.new()
			halo.mesh = disc
			halo.material_override = glow
			halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			visual.add_child(halo)
		item.name = child.name
		item.position = (child as Node3D).global_position
		add_child(item)
		child.queue_free()
