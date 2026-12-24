@tool
class_name FurShells
extends Node
## Legt Fell über ein Netz: baut aus dem Fell-Material eine Kette von Schichten (next_pass).
## PC (Forward+) bekommt viele feine Schichten, Browser und Handy wenige.

@export var mesh: NodePath
@export var fur: ShaderMaterial
@export_range(0, 48) var shells_pc: int = 28
@export_range(0, 24) var shells_simple: int = 12
## Farbtiefe des Fells in der vereinfachten Fassung (Browser/Handy): dunkles Fell braucht weniger, sonst säuft es ab.
@export var simple_depth: float = 1.42

var _simple: bool = false


func _ready() -> void:
	_simple = RenderingServer.get_current_rendering_method() != "forward_plus"
	apply(shells_simple if _simple else shells_pc)


func apply(count: int) -> void:
	var target: MeshInstance3D = get_node_or_null(mesh) as MeshInstance3D
	if target == null or fur == null:
		return
	var first: ShaderMaterial = _layer(0.0)
	var last: ShaderMaterial = first
	for i: int in count:
		var next: ShaderMaterial = _layer(float(i + 1) / float(count))
		last.next_pass = next
		last = next
	target.material_override = first


func _layer(shell: float) -> ShaderMaterial:
	var m: ShaderMaterial = fur.duplicate() as ShaderMaterial
	m.set_shader_parameter(&"shell", shell)
	if _simple:   # gröbere Haare, weniger Flimmern ohne Kantenglättung
		var density: Variant = fur.get_shader_parameter(&"density")
		m.set_shader_parameter(&"density", (float(density) if density != null else 900.0) * 0.62)
		m.set_shader_parameter(&"root_shade", 0.86)
		m.set_shader_parameter(&"light_scale", 0.62)
		m.set_shader_parameter(&"depth_of_color", simple_depth)
	return m
