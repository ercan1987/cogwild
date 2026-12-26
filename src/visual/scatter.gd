class_name Scatter
extends Node3D
## Setzt den Bewuchs einer Landschaft: Für jede Pflanzenart liegen die Standorte als winzige Dreiecke in einem Modell
## (tools/blender/umwelt/build_grafikprobe.py: Mitte = Ort, Punktfarbe = Größe / 3, Drehung / 2π, Farbton). Daraus entsteht je Art
## ein MultiMesh mit dem gleichnamigen Netz aus dem Pflanzen-Modell. Welcher Satz und welcher Anteil, bestimmt die Qualitätsstufe (Graphics).
## Große Landschaften teilen eine Art in Kacheln („Gras_K12“): Die Art ist der Name vor dem Unterstrich, jede Kachel wird ein
## eigenes MultiMesh und kann über view_distance in der Ferne entfallen.

@export_file("*.glb") var plants_pc: String = ""
@export_file("*.glb") var plants_simple: String = ""
@export_file("*.glb") var spots_pc: String = ""
@export_file("*.glb") var spots_simple: String = ""
@export var material: Material
## Arten, die Schatten werfen (große Pflanzen); alles andere nicht – tausende Halme im Schattenbild kosten nur Zeit.
@export var shadow_casters: Array[String] = ["Palme", "PalmeB", "Farn", "Grossblatt", "Kiesel", "KieselB", "Schilf", "Busch", "Pilz"]
## Dasselbe für die vereinfachte Fassung (Browser, Handy): nur die größten.
@export var shadow_casters_simple: Array[String] = ["Palme", "PalmeB"]
## Arten mit eigenem Material (z. B. ohne Wind).
@export var materials: Dictionary[String, Material] = {}
## Sichtweite kleiner Pflanzen in Metern (0 = unbegrenzt), je Art.
@export var view_distance: Dictionary[String, float] = {}


func _ready() -> void:
	var simple: bool = not Graphics.preset.full_plants
	var plants: Node = (load(plants_simple if simple and not plants_simple.is_empty() else plants_pc) as PackedScene).instantiate()
	var spots: Node = (load(spots_simple if simple and not spots_simple.is_empty() else spots_pc) as PackedScene).instantiate()
	if simple:
		shadow_casters = shadow_casters_simple
	for spot: Node in spots.find_children("*", "MeshInstance3D", true, false):
		var plant: MeshInstance3D = plants.find_child(String(spot.name).get_slice("_", 0), true, false) as MeshInstance3D
		if plant:
			_plant(spot as MeshInstance3D, plant.mesh)
	plants.free()
	spots.free()


func _plant(spot: MeshInstance3D, mesh: Mesh) -> void:
	var arrays: Array = spot.mesh.surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX] if arrays[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
	var count: int = (index.size() if not index.is_empty() else points.size()) / 3
	var multi: MultiMesh = MultiMesh.new()
	multi.transform_format = MultiMesh.TRANSFORM_3D
	multi.use_custom_data = true
	multi.use_colors = true        # sonst ist die Punktfarbe im Kompatibilitäts-Renderer schwarz
	multi.mesh = mesh
	var keep: PackedInt32Array = []                                # ausgedünnt nach der Qualitätsstufe: gleichmäßig über die Fläche
	for i: int in count:
		if fposmod(i * 0.61803398875, 1.0) < Graphics.preset.plants:
			keep.append(i)
	multi.instance_count = keep.size()
	for n: int in keep.size():
		var i: int = keep[n]
		var a: int = index[i * 3] if not index.is_empty() else i * 3
		var b: int = index[i * 3 + 1] if not index.is_empty() else i * 3 + 1
		var c: int = index[i * 3 + 2] if not index.is_empty() else i * 3 + 2
		var data: Color = colors[a]
		var size: float = data.r * 3.0
		var basis: Basis = Basis(Vector3.UP, data.g * TAU).scaled(Vector3(size, size * (0.9 + 0.2 * data.b), size))
		multi.set_instance_transform(n, Transform3D(basis, (points[a] + points[b] + points[c]) / 3.0))
		multi.set_instance_color(n, Color.WHITE)
		multi.set_instance_custom_data(n, Color(data.b, 0.0, 0.0, 0.0))
	var node: MultiMeshInstance3D = MultiMeshInstance3D.new()
	node.name = spot.name
	node.multimesh = multi
	var kind: String = String(spot.name).get_slice("_", 0)
	node.material_override = materials.get(kind, material)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if kind in shadow_casters else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var far: float = view_distance.get(kind, 0.0)
	if far > 0.0:
		node.visibility_range_end = far
		node.visibility_range_end_margin = 4.0
		node.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	add_child(node)
