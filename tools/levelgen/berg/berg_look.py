"""Umgebung des Bergs (Klapperklippen 3.0) im Look der Grafikprobe: Stimmung, Sonne, Materialien, das Gelände je Gürtel in der
PC- und der sparsamen Fassung, die Fernform mit dem Umschalter (ZoneLod), Lauffläche, Meer, Grenze und Effekte."""
import math

from kk2_base import subs, nodes, res, xf

T = "res://assets/textures/umwelt/"
SH = "res://assets/shaders/"
M = "res://assets/models/berg/"
MAT = {}


def tex(name):
    return f'ExtResource("{res(T + name + ".png", "Texture2D")}")'


def material(key, shader, **params):
    lines = [f'[sub_resource type="ShaderMaterial" id="{key}"]', f'shader = ExtResource("{res(SH + shader + ".gdshader", "Shader")}")']
    lines += [f"shader_parameter/{k} = {v}" for k, v in params.items()]
    subs.append("\n".join(lines) + "\n")
    MAT[key] = f'SubResource("{key}")'
    return MAT[key]


def environment(guertel=7):
    rock = material("b_rock", "cliff_rock", albedo_tex=tex("fels_farbe"), normal_tex=tex("fels_normal"), moss_tex=tex("gras_farbe"), tile_size=5.4, macro_size=38.0, band_height=7.5)
    mine = material("b_mine", "cliff_rock", albedo_tex=tex("fels_farbe"), normal_tex=tex("fels_normal"), moss_tex=tex("gras_farbe"), tile_size=5.4, macro_size=38.0, band_height=7.5, moss_amount=0.35,
                    tint="Color(0.92, 0.84, 0.86, 1)", dark_tint="Color(0.60, 0.46, 0.50, 1)")
    grass = material("b_grass", "grass_cap", grass_tex=tex("gras_farbe"), dirt_tex=tex("sand_farbe"))
    sand = material("b_sand", "ground_sand", albedo_tex=tex("sand_farbe"), normal_tex=tex("sand_normal"), light_net=tex("schaum_muster"), rock_tex=tex("fels_farbe"))
    water = material("b_water", "shore_water", normal_tex=tex("wasser_normal"), foam_tex=tex("schaum_muster"))
    far = material("b_far", "far_terrain", albedo_tex=tex("fels_farbe"), grass_tex=tex("gras_farbe"))
    material("b_leaf", "foliage", toon_wrap=0.5, rim_strength=0.18)
    material("b_bigleaf", "foliage", up_normal=0.25, toon_wrap=0.35, rim_strength=0.3, wind_strength=0.06)
    material("b_canopy", "foliage", up_normal=0.15, toon_wrap=0.35, rim_strength=0.3, wind_strength=0.05, glow_through=0.15)
    material("b_pebble", "painted_prop", grain_tex=tex("fels_farbe"), grain_size=0.9, grain_level=0.42)
    material("b_prop", "painted_prop", grain_tex=tex("holz_farbe"), stone_tex=tex("stein_farbe"), roof_tex=tex("schindel_farbe"))
    material("b_fall", "fall_band", streak_tex=tex("schaum_muster"))
    material("b_cloud", "painted_prop", grain_tex=tex("holz_farbe"), metal_shine=0.0, near_fade=34.0)       # near_fade: Wer hineinfliegt, sieht sonst nur eine Fläche
    sky = material("b_skymat", "painted_sky", clouds=tex("wolken_band"), ground_color="Color(0.72, 0.87, 0.97, 1)")      # unter dem Horizont: Farbe des fernen Meers im Dunst
    subs.append(f'[sub_resource type="Sky" id="b_sky"]\nsky_material = {sky}\n')
    subs.append('''[sub_resource type="Environment" id="b_env"]
background_mode = 2
sky = SubResource("b_sky")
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
fog_density = 0.0011
fog_aerial_perspective = 0.5
fog_sky_affect = 0.0
adjustment_enabled = true
adjustment_saturation = 1.12
metadata/fertiger_look = true
''')
    subs.append('[sub_resource type="BoxShape3D" id="b_sea"]\nsize = Vector3(6400, 14, 6400)\n')
    subs.append('[sub_resource type="BoxShape3D" id="b_border"]\nsize = Vector3(86, 80, 2)\n')
    nodes.append('[node name="Stimmung" type="WorldEnvironment" parent="."]\nenvironment = SubResource("b_env")\n')
    nodes.append('[node name="Sonne" type="DirectionalLight3D" parent="."]\ntransform = Transform3D(0.766, -0.4924, 0.4132, 0, 0.6428, 0.766, -0.6428, -0.5868, 0.4924, 0, 60, 0)\n'
                 'light_color = Color(1, 0.95, 0.84, 1)\nlight_energy = 1.35\nlight_angular_distance = 1.2\nshadow_enabled = true\nshadow_blur = 1.3\ndirectional_shadow_max_distance = 170.0\n')
    nodes.append(f'[node name="Look" type="Node" parent="." node_paths=PackedStringArray("environment", "sun")]\nscript = ExtResource("{res("res://src/world/level_look.gd", "Script")}")\n'
                 'environment = NodePath("../Stimmung")\nsun = NodePath("../Sonne")\nsimple_shadows = false\n')
    nodes.append('[node name="Gelaende" type="Node3D" parent="."]\n')
    model = res("res://src/visual/renderer_model.gd", "Script")
    for i in range(guertel):
        nodes.append(f'[node name="Guertel{i}" type="Node3D" parent="Gelaende"]\nscript = ExtResource("{model}")\nmodel_pc = "{M}gelaende_{i}.glb"\nmodel_simple = "{M}gelaende_{i}_leicht.glb"\n')
    nodes.append(f'[node name="GelaendeMaterial" type="Node" parent="."]\nscript = ExtResource("{res("res://src/visual/material_prefix.gd", "Script")}")\n'
                 'model = NodePath("../Gelaende")\nslots = Dictionary[String, Material]({\n'
                 f'"Fels": {rock},\n"Fels_4": {mine},\n"Gras": {grass},\n"Sand": {sand},\n"Wasser": {water}\n}})\n'
                 'no_shadow = Array[String](["Wasser", "Sand"])\n')
    nodes.append(f'[node name="Fernform" parent="." instance=ExtResource("{res(M + "fern.glb")}")]\n')
    nodes.append(f'[node name="FernMaterial" type="Node" parent="."]\nscript = ExtResource("{res("res://src/visual/material_prefix.gd", "Script")}")\n'
                 f'model = NodePath("../Fernform")\nslots = Dictionary[String, Material]({{\n"Fern": {far}\n}})\n')
    nodes.append(f'[node name="Sektoren" type="Node" parent="."]\nscript = ExtResource("{res("res://src/world/zone_lod.gd", "Script")}")\n'
                 'near = NodePath("../Gelaende")\nfar = NodePath("../Fernform")\ndistance_simple = 60.0\n')
    nodes.append(f'[node name="Lauffläche" parent="." instance=ExtResource("{res(M + "kollision.glb")}")]\n')
    nodes.append(f'[node name="Meer" type="Area3D" parent="."]\ntransform = {xf(0, 0, 0)}\nscript = ExtResource("{res("res://src/gameplay/water_volume.gd", "Script")}")\nsize = Vector3(6400, 14, 6400)\n')
    nodes.append('[node name="CollisionShape3D" type="CollisionShape3D" parent="Meer"]\nshape = SubResource("b_sea")\n')
    nodes.append('[node name="Grenze" type="StaticBody3D" parent="."]\n')
    for i in range(24):
        a = i * 360 / 24
        x, z = 300 * math.cos(math.radians(a)), 300 * math.sin(math.radians(a))
        nodes.append(f'[node name="Wand{i}" type="CollisionShape3D" parent="Grenze"]\ntransform = {xf(x, 20, z, -a + 90)}\nshape = SubResource("b_border")\n')


def bauten():
    """Bauten des Bergs (tools/blender/berg/berg_bauten.py): ein Modell je Fassung, Materialien nach Netzname, drehende Teile."""
    nodes.append(f'[node name="Bauten" type="Node3D" parent="."]\nscript = ExtResource("{res("res://src/visual/renderer_model.gd", "Script")}")\n'
                 f'model_pc = "{M}bauten.glb"\nmodel_simple = "{M}bauten_leicht.glb"\n')
    nodes.append(f'[node name="BautenMaterial" type="Node" parent="."]\nscript = ExtResource("{res("res://src/visual/material_prefix.gd", "Script")}")\n'
                 'model = NodePath("../Bauten/Modell")\nslots = Dictionary[String, Material]({\n'
                 f'"Bauten": {MAT["b_prop"]},\n"Laub": {MAT["b_canopy"]},\n"Wasserfall": {MAT["b_fall"]},\n"Teich": {MAT["b_water"]},\n"Wolken": {MAT["b_cloud"]}\n}})\n'
                 'no_shadow = Array[String](["Wasserfall", "Teich", "Wolken"])\n')
    spin = res("res://src/visual/spin_group.gd", "Script")
    for name, prefix, speed, extra in (("Muehlenfluegel", "Muehle", 0.06, ""), ("Wandraeder", "Turmrad", 0.03, "alternate = true\n")):
        nodes.append(f'[node name="{name}" type="Node" parent="."]\nscript = ExtResource("{spin}")\nmodel = NodePath("../Bauten/Modell")\nprefix = "{prefix}"\n'
                     f'material = {MAT["b_prop"]}\nturns_per_second = {speed}\nshadows_simple = true\n{extra}')


def bewuchs():
    """Gras, Blumen, Farne und Büsche (tools/blender/berg/berg_streuung.py); kleine Arten entfallen in der Ferne."""
    P = "res://assets/models/grafikprobe/"
    nodes.append(f'[node name="Bewuchs" type="Node3D" parent="."]\nscript = ExtResource("{res("res://src/visual/scatter.gd", "Script")}")\n'
                 f'plants_pc = "{P}pflanzen.glb"\nplants_simple = "{P}pflanzen_leicht.glb"\nspots_pc = "{M}streuung.glb"\nspots_simple = "{M}streuung_leicht.glb"\n'
                 f'material = {MAT["b_leaf"]}\nmaterials = Dictionary[String, Material]({{\n"Grossblatt": {MAT["b_bigleaf"]}\n}})\n'
                 'view_distance = Dictionary[String, float]({\n"Gras": 70.0,\n"GrasB": 70.0,\n"Hochgras": 80.0,\n"BlumeGelb": 85.0,\n"BlumeRosa": 85.0,\n"BlumeWeiss": 85.0,\n'
                 '"Farn": 110.0,\n"Grossblatt": 110.0,\n"Busch": 140.0\n})\n')


def effects():
    nodes.append(f'[node name="Effekte" type="Node3D" parent="."]\nscript = ExtResource("{res("res://src/visual/player_fx.gd", "Script")}")\n'
                 f'player_path = NodePath("../Player")\nring_shader = ExtResource("{res(SH + "ripple_ring.gdshader", "Shader")}")\n')
