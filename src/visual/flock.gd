class_name Flock
extends MultiMeshInstance3D
## Schwarm kleiner Flatterer aus einem einzigen MultiMesh (ein Zeichenaufruf): Schmetterlinge über den Blumen oder Möwen am Himmel.
## Die Bewegung rechnet der Shader (assets/shaders/flock.gdshader). Orte: entweder die Dreiecke eines Marker-Netzes im Modell
## (jedes Dreieck = ein Tier, das Netz wird entfernt) oder die Liste points.

@export var model: NodePath
## Name des Marker-Netzes im Modell (leer = points nutzen).
@export var marker: String = ""
@export var points: PackedVector3Array = []
## Tiere je Ort.
@export var per_point: int = 1
## Spannweite in Metern.
@export var span: float = 0.34
@export var palette: PackedColorArray = [Color(1.0, 0.62, 0.12), Color(0.35, 0.72, 1.0), Color(1.0, 0.95, 0.55), Color(1.0, 0.45, 0.62)]
@export var shader_material: ShaderMaterial
## So weit bewegen sich die Tiere von ihrem Ort weg (für die Sichtbarkeitsprüfung).
@export var reach: float = 3.0


func _ready() -> void:
	var spots: PackedVector3Array = points.duplicate()
	var source: MeshInstance3D = get_node(model).get_node_or_null(marker) as MeshInstance3D if not marker.is_empty() and has_node(model) else null
	if source and source.mesh:
		var verts: PackedVector3Array = source.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		for i: int in range(0, verts.size(), 3):
			spots.append(source.global_transform * verts[i])
		source.queue_free()
	if spots.is_empty():
		return
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 7
	var mm: MultiMesh = MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = _wings()
	mm.instance_count = spots.size() * per_point
	for i: int in mm.instance_count:
		var size: float = rng.randf_range(0.8, 1.25)
		mm.set_instance_transform(i, Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * size), spots[i / per_point]))
		mm.set_instance_color(i, palette[rng.randi() % palette.size()])
		mm.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), 0.0, 0.0))
	multimesh = mm
	material_override = shader_material
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	extra_cull_margin = reach


## Zwei Flügelpaare als flaches Netz: Rumpf in der Mitte, Spitzen außen (UV.x = Seite), vorn etwas breiter.
func _wings() -> ArrayMesh:
	var h: float = span / 2.0
	var verts: PackedVector3Array = [Vector3(0, 0, h * 0.55), Vector3(0, 0, -h * 0.45), Vector3(-h, 0, h * 0.75), Vector3(-h * 0.8, 0, -h * 0.5),
			Vector3(h, 0, h * 0.75), Vector3(h * 0.8, 0, -h * 0.5)]
	var uvs: PackedVector2Array = [Vector2(0, 0), Vector2(0, 1), Vector2(-1, 0), Vector2(-1, 1), Vector2(1, 0), Vector2(1, 1)]
	var dark: Color = Color(0.72, 0.72, 0.72)
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_COLOR] = PackedColorArray([dark, dark, Color.WHITE, Color.WHITE, Color.WHITE, Color.WHITE])
	arrays[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 1, 3, 2, 0, 4, 1, 1, 4, 5])
	var mesh: ArrayMesh = ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh
