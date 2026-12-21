"""Umgebung, Terrain, Wasser und Grenze von Klapperklippen 2.0."""
import math
from kk2_base import S, subs, nodes, res, xf, inst, script_node

G = "res://scenes/gameplay/"

subs.append('''[sub_resource type="ProceduralSkyMaterial" id="skymat"]
sky_top_color = Color(0.2, 0.48, 0.95, 1)
sky_horizon_color = Color(0.7, 0.88, 1, 1)
ground_bottom_color = Color(0.15, 0.4, 0.6, 1)
ground_horizon_color = Color(0.7, 0.88, 1, 1)
sun_angle_max = 20.0
''')
subs.append('[sub_resource type="Sky" id="sky"]\nsky_material = SubResource("skymat")\n')
subs.append('''[sub_resource type="Environment" id="env"]
background_mode = 2
sky = SubResource("sky")
ambient_light_source = 3
ambient_light_energy = 0.85
fog_enabled = true
fog_mode = 1
fog_light_color = Color(0.7, 0.88, 1, 1)
fog_density = 0.7
fog_depth_begin = 80.0
fog_depth_end = 260.0
''')
subs.append('[sub_resource type="BoxShape3D" id="border"]\nsize = Vector3(32, 60, 2)\n')


def environment():
    nodes.append('[node name="WorldEnvironment" type="WorldEnvironment" parent="."]\nenvironment = SubResource("env")\n')
    nodes.append('[node name="Sonne" type="DirectionalLight3D" parent="."]\ntransform = Transform3D(0.8192, 0.4698, -0.329, 0, 0.5736, 0.8192, 0.5736, -0.671, 0.4698, 0, 40, 0)\nlight_energy = 1.1\n')
    inst("Terrain", "res://assets/models/levels/klapperklippen_terrain.glb", ".", 0, 0, 0)
    nodes.append(f'[node name="TerrainMaterial" type="Node" parent="Terrain"]\nscript = ExtResource("{res("res://src/core/material_applier.gd", "Script")}")\n'
                 f'material = ExtResource("{res("res://assets/shaders/toon_kit_material.tres", "Material")}")\nno_fade = true\n')
    inst("Meer", G + "water/water_volume.tscn", ".", 0, 0, 0, 0, "size = Vector3(440, 14, 440)\n")
    inst("See", G + "water/water_volume.tscn", ".", S.LAKE[0], S.LAKE_SURFACE, S.LAKE[1], 0, "size = Vector3(40, 10, 40)\n")
    nodes.append('[node name="Grenze" type="StaticBody3D" parent="."]\n')
    for i in range(24):
        a = i * 360 / 24
        x, z = 104 * math.cos(math.radians(a)), 104 * math.sin(math.radians(a))
        nodes.append(f'[node name="Wand{i}" type="CollisionShape3D" parent="Grenze"]\ntransform = {xf(x, 20, z, -a + 90)}\nshape = SubResource("border")\n')


def player_and_ui(x, z):
    nodes.append(f'[node name="Player" parent="." instance=ExtResource("{res("res://scenes/player/player.tscn")}")]\ntransform = {xf(x, S.height(x, z) + 0.2, z)}\n')
    nodes.append(f'[node name="CameraRig" parent="." instance=ExtResource("{res("res://scenes/camera/camera_rig.tscn")}")]\ntarget_path = NodePath("../Player")\n')
    nodes.append(f'[node name="Hud" parent="." instance=ExtResource("{res("res://scenes/ui/hud.tscn")}")]\n')
    nodes.append(f'[node name="DialogueBox" parent="." instance=ExtResource("{res("res://scenes/ui/dialogue_box.tscn")}")]\n')
    nodes.append(f'[node name="DebugOverlay" parent="." instance=ExtResource("{res("res://scenes/ui/debug_overlay.tscn")}")]\nvisible = false\n')
