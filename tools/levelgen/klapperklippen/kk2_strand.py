"""1. Ankunftsstrand (Süd) + Hub-Platz vor dem Klapperfels."""
from kk2_base import S, H, group, inst, on_ground, script_node, paths, screw_path
from kk2_res import G, C, K, PR, L, T, PL, LF, PZ, GEAR, SCREW, KEY, HONEY, HIDDEN


def build() -> int:
    n = 0
    group("Strand")
    # Uhrwerk-Boot mit Steg, Roboter-Zahnrad an Bord
    inst("Boot", L + "clock_boat.tscn", "Strand", 6, 0, 77)
    inst("RoboterZahnrad", GEAR, "Strand", 6, 3.0, 79, 0, HIDDEN)
    inst("BootSteg", K + "bridge_plank.tscn", "Strand", 6, 1.0, 67.5)
    n += screw_path("SchraubenBoot", "Strand", [(6, 1.0, 66), (6, 1.0, 70), (6, 1.7, 74), (6, 1.7, 81)], 3, air=True)
    for i, (x, z) in enumerate([(2.5, 64), (9.5, 63.5)]):
        on_ground(f"Kiste{i}", G + "breakable_crate.tscn", "Strand", x, z, i * 30, 'amount = 1\n')
    n += 2
    # Brotkrumen-Schrauben vom Start zum Hub, Dünenfels als erster Hüpfer
    n += screw_path("SchraubenStrand", "Strand", [(0, None, 52), (0, None, 42), (1, None, 32), (2, None, 26)], 3)
    n += screw_path("SchraubenDuene", "Strand", [(-7, 3.3, 46)], 1)
    # Kurbelfels: Palme hoch, oben der Stampf-Schalter -> Schlüssel taucht im Meer auf
    on_ground("KurbelPalme", T + "palm.tscn", "Strand", 13.6, 41.5, 0)
    inst("Stampfschalter", PZ + "pound_switch.tscn", "Strand", 20, 4.5 + 0.69, 42)
    inst("MeerSchluessel", KEY, "Strand", 23, -3.2, 76, 0, HIDDEN)
    script_node("SchalterZaehler", "res://src/puzzles/logic_counter.gd", "Strand", f'sources = {paths("../Stampfschalter")}\nreward_target = NodePath("../MeerSchluessel")\n')
    n += screw_path("SchraubenKurbelfels", "Strand", [(22.5, 4.6, 44)], 1)
    # Brandungsfels: Sprungmuschel -> Trittfels -> Palme -> oben Roboter und Honig
    on_ground("Sprungmuschel", T + "bounce_clam.tscn", "Strand", -14, 61.5)
    inst("FelsPalme", T + "palm.tscn", "Strand", -16.6, 4.5, 68.0)
    inst("Roboter1", G + "windup_robot.tscn", "Strand", -22, 9.0, 63, 160)
    inst("BrandungsHonig", HONEY, "Strand", -24, 9.6, 66)
    n += screw_path("SchraubenBrandung", "Strand", [(-19.5, 9.1, 62), (-24.5, 9.1, 63)], 2)
    # Felsbogen: gehaltener Sprung auf der Muschel, oben Schrauben, über Bröckelplatten zur Fasskanzel
    on_ground("BogenMuschel", T + "bounce_clam.tscn", "Strand", 36.0, 56.0)
    n += screw_path("SchraubenBogen", "Strand", [(33.5, 9.1, 61), (40.5, 9.1, 62)], 2)
    for i, (x, z) in enumerate([(32, 65.5), (28.5, 67.5)]):
        inst(f"Broeckel{i}", PL + "crumble_slab.tscn", "Strand", x, 8.3 - i * 0.6, z)
    inst("KanzelStampf", PZ + "pound_spot.tscn", "Strand", 22, 7.0, 68)
    inst("KanzelHonig", HONEY, "Strand", 22, 7.6, 68, 0, HIDDEN)
    # Bonus-Fass auf dem flachen Strand
    inst("BonusZahnrad", GEAR, "Strand", 16, H(16, 54) + 1.3, 54, 0, HIDDEN)
    on_ground("BonusFass", G + "bonus_barrel.tscn", "Strand", 16, 54, 0, 'reward_target = NodePath("../BonusZahnrad")\nring_radius = 7.0\n')
    # Gefahren, Palmen, Leben
    for i, (x, z) in enumerate([(-6, 59.5), (9, 58.5), (27, 57)]):
        on_ground(f"Seeigel{i}", G + "hazards/sea_urchin.tscn", "Strand", x, z)
    for i, (x, z) in enumerate([(-30, 56), (30, 50), (-2, 50)]):
        on_ground(f"Palme{i}", T + "palm.tscn", "Strand", x, z, i * 70)
    n += screw_path("SchraubenPalmen", "Strand", [(-30 + 0.9, H(-30, 56) + 5.8, 56)], 1, air=True)
    for i, (x, z) in enumerate([(-10, 57), (4, 60), (20, 60), (-26, 60)]):
        on_ground(f"Krabbe{i}", LF + "beach_crab.tscn", "Strand", x, z, i * 80)
    for i, (x, y, z) in enumerate([(-6, 12, 60), (26, 14, 56)]):
        inst(f"Moewe{i}", LF + "gull.tscn", "Strand", x, y, z)
    for i, (x, z) in enumerate([(-4, 72), (16, 74)]):
        inst(f"Fisch{i}", LF + "fish_jumper.tscn", "Strand", x, 0, z, i * 90)
    for i, (x, z) in enumerate([(-12, 54), (24, 50)]):
        on_ground(f"Stein{i}", PR + "rock_small.tscn", "Strand", x, z, i * 70)
    # Hub-Platz: Wegweiser, Kisten, Honig
    on_ground("Wegweiser", G + "npcs/sign.tscn", "Strand", 5, 24, 0, 'dialogue_ids = PackedStringArray("kk_schild_hub")\nrepeat_ids = PackedStringArray("kk_schild_hub")\n')
    on_ground("HubKrug", G + "clay_pot.tscn", "Strand", -3, 20)
    return n
