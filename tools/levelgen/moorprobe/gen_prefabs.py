"""Erzeugt die Baukasten-Szenen für Weltuhr- und Rätsel-Objekte (scenes/moorprobe/*.tscn) aus den Modellen
in assets/models/moorprobe/. Aufruf: python3 tools/levelgen/moorprobe/gen_prefabs.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import mp_layout as L  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(ROOT, "scenes", "moorprobe")
MOD = "res://assets/models/moorprobe/"
TOON = "res://assets/shaders/toon_kit_material.tres"
METAL = "res://assets/shaders/toon_metal_material.tres"
GLOW = "res://assets/shaders/glow_material.tres"
APPLIER = "res://src/core/material_applier.gd"


class Scene:
    def __init__(self):
        self.ext, self.subs, self.nodes = [], [], []

    def res(self, path, kind):
        rid = f"{len(self.ext) + 1}"
        self.ext.append(f'[ext_resource type="{kind}" path="{path}" id="{rid}"]')
        return rid

    def sub(self, kind, sid, body):
        self.subs.append(f'[sub_resource type="{kind}" id="{sid}"]\n{body}')

    def node(self, text):
        self.nodes.append(text)

    def model(self, glb, parent=".", name="Model", mat=TOON, transform="", vis_end=0.0):
        m = self.res(MOD + glb + ".glb", "PackedScene")
        a, t = self.res(APPLIER, "Script"), self.res(mat, "Material")
        tr = f"transform = {transform}\n" if transform else ""
        self.node(f'[node name="{name}" parent="{parent}" instance=ExtResource("{m}")]\n{tr}')
        p = name if parent == "." else f"{parent}/{name}"
        ve = f"visibility_end = {vis_end}\n" if vis_end else ""
        self.node(f'[node name="Mat" type="Node" parent="{p}"]\nscript = ExtResource("{a}")\nmaterial = ExtResource("{t}")\n{ve}')

    def save(self, name, root):
        txt = "[gd_scene format=3]\n\n" + "\n".join(self.ext) + "\n\n" + "\n".join(self.subs) + "\n" + root + "\n" + "\n".join(self.nodes)
        open(os.path.join(OUT, name + ".tscn"), "w").write(txt)


def scripted(name, script, glb, root_type="Node3D", props="", mat=TOON, shapes=(), body="StaticBody3D", vis_end=0.0, model_tr=""):
    s = Scene()
    sc = s.res(script, "Script") if script else None
    root = f'[node name="{name}" type="{root_type}"]\n' + (f'script = ExtResource("{sc}")\n' if sc else "") + props
    if glb:
        s.model(glb, mat=mat, vis_end=vis_end, transform=model_tr)
    if shapes:
        parent = "."
        if body:
            s.node(f'[node name="Body" type="{body}" parent="."]\n')
            parent = "Body"
        for i, (kind, body_txt, tr) in enumerate(shapes):
            s.sub(kind, f"s{i}", body_txt)
            s.node(f'[node name="Shape{i}" type="CollisionShape3D" parent="{parent}"]\ntransform = {tr}\nshape = SubResource("s{i}")\n')
    return s, root


def T(x=0.0, y=0.0, z=0.0, s=1.0):
    return f"Transform3D({s}, 0, 0, 0, {s}, 0, 0, 0, {s}, {x}, {y}, {z})"


def cyl(r, h):
    return ("CylinderShape3D", f"radius = {r}\nheight = {h}\n")


def box(x, y, z):
    return ("BoxShape3D", f"size = Vector3({x}, {y}, {z})\n")


def main():
    os.makedirs(OUT, exist_ok=True)
    P = "res://src/puzzles/"
    s, r = scripted("ClockCrank", P + "clock_crank.gd", "clock_crank", props="prompt_height = 2.3\n", shapes=[(*cyl(0.2, 1.6), T(0, 0.8))])
    s.save("clock_crank", r)
    s, r = scripted("Pump", P + "basin_pump.gd", "pump", mat=METAL, shapes=[(*cyl(0.4, 1.2), T(0, 0.6))])
    s.save("pump", r)
    s, r = scripted("Lever", P + "condition_lever.gd", "lever", mat=METAL)
    s.save("lever", r)
    s, r = scripted("Latch", P + "condition_lever.gd", "latch", mat=METAL, props="who = 1\nradius = 1.2\nprompt_height = 0.9\nonce = true\n", model_tr=T(s=0.6))
    s.save("latch", r)
    for c in "rgb":
        s, r = scripted("Dial", P + "code_dial.gd", "dial_" + c, mat=METAL, props="prompt_height = 0.6\n")
        s.save("dial_" + c, r)
    # Tresor: Zahlenschloss mit drei Drehrädern auf der Tür, Tür gleitet zur Seite
    s, r = scripted("Tresor", P + "dial_lock.gd", "tresor", mat=METAL,
                    props='dials = Array[NodePath]([NodePath("Door/DialR"), NodePath("Door/DialG"), NodePath("Door/DialB")])\n')
    mover = s.res(P + "reward_mover.gd", "Script")
    s.sub("BoxShape3D", "door", "size = Vector3(1.5, 1.7, 0.14)\n")
    s.node(f'[node name="Door" type="AnimatableBody3D" parent="."]\nscript = ExtResource("{mover}")\noffset = Vector3(1.65, 0, 0)\nduration = 1.6\n')
    s.model("tresor_door", parent="Door", mat=METAL)
    s.node('[node name="Shape" type="CollisionShape3D" parent="Door"]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1.1, -0.76)\nshape = SubResource("door")\n')
    for i, c in enumerate("RGB"):
        d = s.res(f"res://scenes/moorprobe/dial_{c.lower()}.tscn", "PackedScene")
        s.node(f'[node name="Dial{c}" parent="Door" instance=ExtResource("{d}")]\ntransform = {T(-0.45 + i * 0.45, 1.35, -0.84)}\n')
    s.save("tresor", r)
    s, r = scripted("Hemmung", P + "carryable.gd", "hemmung", mat=METAL, props='item_id = &"hemmung"\n')
    s.save("hemmung", r)
    s, r = scripted("Socket", P + "item_socket.gd", "socket", mat=METAL, props='accepts = &"hemmung"\nprompt_height = 2.2\n', model_tr=T(0, -1.4, 0))
    s.save("socket", r)
    s, r = scripted("Grille", P + "reward_mover.gd", "grille", root_type="AnimatableBody3D", mat=METAL, props="offset = Vector3(0, 2.75, 0)\nduration = 1.5\n")
    s.save("grille", r)
    for n in ("gate", "exit_door"):
        s, r = scripted("Gate", P + "reward_mover.gd", n, root_type="AnimatableBody3D", mat=METAL if n == "gate" else TOON,
                        props="offset = Vector3(0, 3.4, 0)\nduration = 2.0\nshake = 0.2\n")
        s.save(n, r)
    s, r = scripted("MudLid", P + "mud_lid.gd", "mud_lid")
    s.save("mud_lid", r)
    s, r = scripted("CuckooDoor", P + "cuckoo_door.gd", "cuckoo_door", root_type="AnimatableBody3D")
    s.save("cuckoo_door", r)
    s, r = scripted("Fungus", None, "fungus", mat=GLOW)
    s.save("fungus", r)
    s, r = scripted("RotArm", "res://src/gameplay/rotator.gd", "rot_arm", root_type="AnimatableBody3D",
                    props="axis = Vector3(0, 1, 0)\ndegrees_per_second = 0.0\n", shapes=[(*box(L.ARM_LEN - 0.5, 0.2, 1.5), T((L.ARM_LEN + 0.5) / 2, 0.05, 0))], body=None)
    s.save("rot_arm", r)
    s, r = scripted("Sign", P + "readable_sign.gd", "sign", props="prompt_height = 2.4\n")
    s.save("sign", r)
    s, r = scripted("PipTube", P + "pip_tube.gd", None)
    s.node(f'[node name="Spawn" type="Marker3D" parent="."]\ntransform = {T(-0.9, 0.35, 0)}\n')
    s.save("pip_tube", r)
    s, r = scripted("PipExit", P + "pip_tube.gd", None, props="exit = true\n")
    s.save("pip_exit", r)
    # Pip allein: kleiner Körper (passt durch 0.7-m-Röhren), gleiche Ebene wie Rusty (Wasser, Sammelobjekte)
    s, r = scripted("PipSolo", "res://src/player/pip_solo.gd", None, root_type="CharacterBody3D",
                    props=f'collision_layer = 2\ncollision_mask = 1\nconfig = ExtResource("cfg")\n')
    s.ext.append('[ext_resource type="Resource" path="res://resources/pip_config.tres" id="cfg"]')
    s.sub("CapsuleShape3D", "cap", "radius = 0.16\nheight = 0.46\n")
    s.node('[node name="CollisionShape3D" type="CollisionShape3D" parent="."]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.23, 0)\nshape = SubResource("cap")\n')
    s.node('[node name="Visual" type="Node3D" parent="."]\n')
    s.model("pip", parent="Visual")
    s.save("pip_solo", r)
    # Leuchtpilz, der nachts unter Rusty verlöscht (Bröckel-Plattform) – schnell weiterhüpfen
    s, r = scripted("FungusFading", "res://src/gameplay/platforms/crumble_platform.gd", None, root_type="AnimatableBody3D",
                    props="shake_time = 1.0\nrespawn = 3.0\n", shapes=[(*cyl(0.95, 0.3), T(0, -0.05, 0))], body=None)
    s.node('[node name="Model" type="Node3D" parent="."]\n')
    s.model("fungus", parent="Model", name="Fungus", mat=GLOW)
    s.sub("CylinderShape3D", "det", "radius = 0.9\nheight = 0.6\n")
    s.node('[node name="Detector" type="Area3D" parent="."]\n')
    s.node('[node name="Shape" type="CollisionShape3D" parent="Detector"]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.35, 0)\nshape = SubResource("det")\n')
    s.save("fungus_fading", r)
    # Bewohner (NpcBase): Dialoge setzt das Level
    for name, glb, h in (("Quak", "npc_quak", 1.9), ("Motte", "npc_motte", 2.2)):
        s, r = scripted(name, "res://src/gameplay/npc_base.gd", None, shapes=[(*cyl(0.5, 1.6), T(0, 0.8, 0))])
        s.node('[node name="Visual" type="Node3D" parent="."]\n')
        s.model(glb, parent="Visual")
        eyes = s.res("res://scenes/player/googly_eyes.tscn", "PackedScene")
        font = s.res("res://assets/fonts/LilitaOne-Regular.ttf", "FontFile")
        s.node(f'[node name="Eyes" parent="Visual" instance=ExtResource("{eyes}")]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, {h - 0.6}, -0.34)\nspacing = 0.26\neye_radius = 0.09\n')
        s.node(f'[node name="Prompt" type="Label3D" parent="."]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, {h + 0.5}, 0)\npixel_size = 0.008\nbillboard = 1\n'
               f'no_depth_test = true\nmodulate = Color(1, 0.9, 0.4, 1)\noutline_modulate = Color(0.08, 0.05, 0.1, 1)\ntext = "F  Reden"\nfont = ExtResource("{font}")\nfont_size = 40\noutline_size = 12\n')
        s.save("npc_" + name.lower(), r)
    print("Prefabs geschrieben:", len(os.listdir(OUT)))


main()
