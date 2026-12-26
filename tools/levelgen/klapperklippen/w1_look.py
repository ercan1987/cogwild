"""Umgebung von Welt 1 im Look der Grafikprobe: Stimmung, Sonne, Materialien, das neue Gelände samt Lauffläche, Wasser und Effekte.
Ersetzt kk2_env.environment() der bisherigen Szene; die Zonen-Module (Aufgaben, Gegner, Sammelobjekte) bleiben dieselben."""
import math

from kk2_base import S, subs, nodes, res, xf

T = "res://assets/textures/umwelt/"
SH = "res://assets/shaders/"
M = "res://assets/models/welt1/"


def tex(name):
    return f'ExtResource("{res(T + name + ".png", "Texture2D")}")'


def material(key, shader, **params):
    lines = [f'[sub_resource type="ShaderMaterial" id="{key}"]', f'shader = ExtResource("{res(SH + shader + ".gdshader", "Shader")}")']
    lines += [f"shader_parameter/{k} = {v}" for k, v in params.items()]
    subs.append("\n".join(lines) + "\n")
    return f'SubResource("{key}")'


def environment():
    rock = material("w1_rock", "cliff_rock", albedo_tex=tex("fels_farbe"), normal_tex=tex("fels_normal"), moss_tex=tex("gras_farbe"), tile_size=4.2)
    grass = material("w1_grass", "grass_cap", grass_tex=tex("gras_farbe"), dirt_tex=tex("sand_farbe"))
    sand = material("w1_sand", "ground_sand", albedo_tex=tex("sand_farbe"), normal_tex=tex("sand_normal"), light_net=tex("schaum_muster"), rock_tex=tex("fels_farbe"))
    slab = material("w1_slab", "cliff_rock", albedo_tex=tex("stein_farbe"), normal_tex=tex("stein_normal"), moss_tex=tex("gras_farbe"), tile_size=3.0, moss_amount=0.0,
                    normal_strength=0.7, dark_tint="Color(0.74, 0.62, 0.56, 1)", tint="Color(1.0, 1.0, 1.12, 1)")
    leaf = material("w1_leaf", "foliage", toon_wrap=0.5, rim_strength=0.18)
    bigleaf = material("w1_bigleaf", "foliage", up_normal=0.25, toon_wrap=0.35, rim_strength=0.3, wind_strength=0.06)
    pebble = material("w1_pebble", "painted_prop", grain_tex=tex("fels_farbe"), grain_size=0.9, grain_level=0.42)
    water = material("w1_water", "shore_water", normal_tex=tex("wasser_normal"), foam_tex=tex("schaum_muster"))
    sky = material("w1_skymat", "painted_sky", clouds=tex("wolken_band"))
    subs.append(f'[sub_resource type="Sky" id="w1_sky"]\nsky_material = {sky}\n')
    subs.append('''[sub_resource type="Environment" id="w1_env"]
background_mode = 2
sky = SubResource("w1_sky")
ambient_light_source = 2
ambient_light_color = Color(0.84, 0.84, 0.92, 1)
ambient_light_energy = 0.85
reflected_light_source = 2
tonemap_mode = 0
ssao_enabled = true
ssao_radius = 1.6
ssao_intensity = 1.7
ssil_enabled = true
glow_enabled = true
glow_intensity = 0.45
glow_bloom = 0.04
fog_enabled = true
fog_light_color = Color(0.74, 0.88, 0.98, 1)
fog_density = 0.0016
fog_aerial_perspective = 0.5
fog_sky_affect = 0.0
adjustment_enabled = true
adjustment_saturation = 1.12
metadata/fertiger_look = true
''')
    subs.append('[sub_resource type="BoxShape3D" id="w1_sea"]\nsize = Vector3(440, 14, 440)\n')
    subs.append('[sub_resource type="BoxShape3D" id="w1_lake"]\nsize = Vector3(40, 10, 40)\n')
    nodes.append('[node name="Stimmung" type="WorldEnvironment" parent="."]\nenvironment = SubResource("w1_env")\n')
    nodes.append('[node name="Sonne" type="DirectionalLight3D" parent="."]\ntransform = Transform3D(0.766, -0.4924, 0.4132, 0, 0.6428, 0.766, -0.6428, -0.5868, 0.4924, 0, 60, 0)\n'
                 'light_color = Color(1, 0.95, 0.84, 1)\nlight_energy = 1.35\nlight_angular_distance = 1.2\nshadow_enabled = true\nshadow_blur = 1.3\ndirectional_shadow_max_distance = 120.0\n')
    nodes.append(f'[node name="Look" type="Node" parent="." node_paths=PackedStringArray("environment", "sun")]\nscript = ExtResource("{res("res://src/world/level_look.gd", "Script")}")\n'
                 'environment = NodePath("../Stimmung")\nsun = NodePath("../Sonne")\nsimple_shadows = false\n')
    nodes.append(f'[node name="Gelaende" type="Node3D" parent="."]\nscript = ExtResource("{res("res://src/visual/renderer_model.gd", "Script")}")\n'
                 f'model_pc = "{M}gelaende.glb"\nmodel_simple = "{M}gelaende_leicht.glb"\n')
    old = f'ExtResource("{res(SH + "toon_kit_material.tres", "Material")}")'
    nodes.append(f'[node name="GelaendeMaterial" type="Node" parent="."]\nscript = ExtResource("{res("res://src/visual/material_prefix.gd", "Script")}")\n'
                 'model = NodePath("../Gelaende/Modell")\nslots = Dictionary[String, Material]({\n'
                 f'"Fels": {rock},\n"Gras": {grass},\n"Wiese": {grass},\n"Sand": {sand},\n"Platten": {slab},\n"Wasser": {water},\n"See": {water},\n"Stege": {old}\n}})\n'
                 'no_shadow = Array[String](["Wasser", "See", "Sand", "Platten"])\n')
    P = "res://assets/models/grafikprobe/"
    nodes.append(f'[node name="Bewuchs" type="Node3D" parent="."]\nscript = ExtResource("{res("res://src/visual/scatter.gd", "Script")}")\n'
                 f'plants_pc = "{P}pflanzen.glb"\nplants_simple = "{P}pflanzen_leicht.glb"\nspots_pc = "{M}streuung.glb"\nspots_simple = "{M}streuung_leicht.glb"\n'
                 f'material = {leaf}\nmaterials = Dictionary[String, Material]({{\n"Grossblatt": {bigleaf},\n"Kiesel": {pebble},\n"KieselB": {pebble}\n}})\n'
                 'view_distance = Dictionary[String, float]({\n"Gras": 75.0,\n"GrasB": 75.0,\n"BlumeGelb": 90.0,\n"BlumeRosa": 90.0,\n"BlumeWeiss": 90.0,\n"Hochgras": 80.0\n})\n')
    nodes.append(f'[node name="Lauffläche" parent="." instance=ExtResource("{res(M + "kollision.glb")}")]\n')
    water_script = res("res://src/gameplay/water_volume.gd", "Script")
    for name, (x, y, z), shape, size in (("Meer", (0, 0, 0), "w1_sea", "440, 14, 440"), ("See", (S.LAKE[0], S.LAKE_SURFACE, S.LAKE[1]), "w1_lake", "40, 10, 40")):
        nodes.append(f'[node name="{name}" type="Area3D" parent="."]\ntransform = {xf(x, y, z)}\nscript = ExtResource("{water_script}")\nsize = Vector3({size})\n')
        nodes.append(f'[node name="CollisionShape3D" type="CollisionShape3D" parent="{name}"]\nshape = SubResource("{shape}")\n')
    nodes.append('[node name="Grenze" type="StaticBody3D" parent="."]\n')
    for i in range(24):
        a = i * 360 / 24
        x, z = 104 * math.cos(math.radians(a)), 104 * math.sin(math.radians(a))
        nodes.append(f'[node name="Wand{i}" type="CollisionShape3D" parent="Grenze"]\ntransform = {xf(x, 20, z, -a + 90)}\nshape = SubResource("border")\n')


def effects():
    nodes.append(f'[node name="Effekte" type="Node3D" parent="."]\nscript = ExtResource("{res("res://src/visual/player_fx.gd", "Script")}")\n'
                 f'player_path = NodePath("../Player")\nring_shader = ExtResource("{res(SH + "ripple_ring.gdshader", "Shader")}")\n')
