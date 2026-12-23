class_name TouchConfig
extends Resource
## Werte der Touch-Steuerung (Handy/Tablet). Größen in Anteilen der Bildschirmhöhe, damit es auf
## jedem Gerät gleich groß wirkt. Im Inspector live justierbar.

@export_group("Stick")
@export var stick_radius: float = 0.11            ## Ausschlag-Radius (Anteil der Höhe)
@export var stick_deadzone: float = 0.1           ## innerer Bereich ohne Wirkung (Anteil des Radius)
@export var stick_full: float = 0.85              ## ab hier volle Geschwindigkeit (Anteil des Radius)
@export var stick_curve: float = 1.3              ## > 1 = feineres Schleichen bei kleinen Ausschlägen
@export var stick_zone: float = 0.5               ## linker Bildschirmanteil, in dem der Stick erscheint
@export var stick_knob_smooth: float = 28.0       ## wie schnell der Knopf dem Daumen folgt (nur Optik)
@export_group("Kamera")
@export var camera_deg_per_height: float = 230.0  ## Grad Drehung für einen Wisch über die ganze Höhe
@export var camera_pitch_factor: float = 0.55
@export var camera_inertia: float = 0.07          ## Nachgleiten nach dem Loslassen (Sekunden)
@export var camera_inertia_max: float = 200.0     ## höchste Nachgleit-Geschwindigkeit (Grad/s)
@export var camera_smooth: float = 0.35           ## Glättung ruckeliger Touch-Ereignisse (0 = aus)
@export var jump_drag_start: float = 1.15          ## Vom Sprung-Knopf so weit (× Radius) wegwischen = Kamera drehen
@export_group("Knöpfe")
@export var edge_margin: float = 0.04              ## Abstand zu Bildschirmrand, Notch und Home-Leiste (Anteil der Höhe)
@export var button_radius: float = 0.085
@export var jump_scale: float = 1.25
@export var hit_scale: float = 1.3                ## Trefferfläche größer als der sichtbare Knopf
@export var opacity: float = 0.6
@export var opacity_pressed: float = 0.9
@export var haptic_ms: int = 12
