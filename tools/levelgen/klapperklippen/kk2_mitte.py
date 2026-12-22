"""Übergänge und Inselmitte: kleine Felsen, Tiere, Krüge, Kisten mit Honig, Stampf-Stellen, Käfer –
damit es zwischen den großen Zonen überall etwas zu tun gibt (Dichte-Messung: tools/tests/kk2_density)."""
from kk2_base import H, group, inst, on_ground, res
from kk2_res import G, PR, T, LF, PZ, EN, HONEY, HIDDEN


def honey_crate(name, parent, x, z, yaw=0.0):
    on_ground(name, G + "breakable_crate.tscn", parent, x, z, yaw, f'contents = ExtResource("{res(HONEY)}")\nkind = &"honey"\namount = 1\n')


def hidden_honey(name, parent, x, z):
    """Stampf-Stelle mit verstecktem Honigtopf."""
    on_ground(name, PZ + "pound_spot.tscn", parent, x, z, 0, f'reward = NodePath("../{name}Honig")\n')
    inst(f"{name}Honig", HONEY, parent, x, H(x, z) + 0.6, z, 0, HIDDEN)


def build() -> int:
    group("Mitte")
    # Kleine Felsen: jeder hat etwas oben drauf oder daneben
    on_ground("RundfelsPalme", T + "palm.tscn", "Mitte", -10.0, 9.5, 40)
    on_ground("RundfelsKrug", G + "clay_pot.tscn", "Mitte", -14.5, 7.5)
    honey_crate("BrueckenKiste", "Mitte", 22.5, 22)
    on_ground("DuenenMuschel", T + "bounce_clam.tscn", "Mitte", 18.5, 31.0)
    on_ground("DuenenIgel", G + "hazards/sea_urchin.tscn", "Mitte", 26, 32)
    on_ground("PilzfelsPilz", T + "bounce_mushroom.tscn", "Mitte", -20.2, 10.5)
    hidden_honey("PilzfelsStampf", "Mitte", -26, 7.5)
    on_ground("SeefelsKrug", G + "clay_pot.tscn", "Mitte", -21, -33)
    honey_crate("WegfelsKiste", "Mitte", 22, -27, 20)
    inst("HuepfHonig", HONEY, "Mitte", 8.5, 5.9, -40.2)
    # Stampf-Stellen, Krüge, Kisten und Köder-Buddelstellen in den Ebenen
    for i, (x, z) in enumerate([(8, 13), (-5, 33), (31, 9), (-19, 43), (40, -40)]):
        hidden_honey(f"Stampf{i}", "Mitte", x, z)
    for i, (x, z) in enumerate([(-8, 15), (13, 31), (-52, 4), (31, -44), (-6, -31)]):
        on_ground(f"Krug{i}", G + "clay_pot.tscn", "Mitte", x, z, i * 35)
    for i, (x, z) in enumerate([(55, -16.5), (56.6, -18), (28, -38), (-57, 9)]):
        honey_crate(f"HonigKiste{i}", "Mitte", x, z, i * 25)
    for i, (x, z) in enumerate([(2, -32), (-12, 38)]):
        on_ground(f"Koeder{i}", PZ + "dig_spot.tscn", "Mitte", x, z, 0, "", dy=0.02)
    # Rostkäfer auf Streife (einzeln, ohne Belohnung) – Kampf zwischendurch
    for i, (x, z) in enumerate([(-22, 26), (30, 4), (-4, -36), (16, -33), (24, -20)]):
        on_ground(f"Streife{i}", EN + "rust_beetle.tscn", "Mitte", x, z, i * 60, dy=0.1)
    # Tiere: Frösche am See, Krabben am Strand, Schmetterlinge über Wiesen und Felsen
    for i, (x, z) in enumerate([(-29, -12), (-48, -7), (-55, -18), (-27, -30), (-36, -39), (-20, -36)]):
        on_ground(f"Frosch{i}", LF + "frog.tscn", "Mitte", x, z, i * 70)
    for i, (x, z) in enumerate([(30, 30), (20, 36), (40, 54), (-36, 56)]):
        on_ground(f"Krabbe{i}", LF + "beach_crab.tscn", "Mitte", x, z, i * 50)
    for i, (x, z) in enumerate([(-14, 12), (22, 18), (-25, 4), (4, -36), (-40, 20), (-20, 40), (30, -40), (-54, 8), (10, 20), (-8, 2)]):
        inst(f"Falter{i}", LF + "butterfly.tscn", "Mitte", x, H(x, z) + 1.6, z)
    # Restlücken der Dichte-Messung
    for i, (x, z) in enumerate([(-31, 17), (16, 3), (43, -17), (53, 22), (-16, -21), (-30, 5)]):
        on_ground(f"Luecke{i}", G + "clay_pot.tscn", "Mitte", x, z, i * 40)
    for i, (x, z) in enumerate([(-34, 13), (41, -21), (55, 47)]):
        hidden_honey(f"LueckenStampf{i}", "Mitte", x, z)
    on_ground("LueckenPalme", T + "palm.tscn", "Mitte", 11.0, 11.0, 200)
    inst("FelsKrug", G + "clay_pot.tscn", "Mitte", 67, 8.0, -30.5)
    inst("BankKrug", G + "clay_pot.tscn", "Mitte", -40, 7.0, -48.5)
    for i, (x, z) in enumerate([(56, 28), (57, 40), (32, -55), (36, 22)]):
        on_ground(f"KrabbeOst{i}", LF + "beach_crab.tscn", "Mitte", x, z, i * 40)
    for i, (x, z) in enumerate([(-31, 20), (44, -18), (-40, -49), (-16, -19)]):
        inst(f"FalterB{i}", LF + "butterfly.tscn", "Mitte", x, H(x, z) + 1.6, z)
    return 0
