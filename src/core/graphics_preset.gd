class_name GraphicsPreset
extends Resource
## Eine Qualitätsstufe der Grafik (resources/graphics/*.tres). Welche Stufe gilt, wählt man im Menü; das Autoload „Graphics“ wendet
## sie an. Ziel sind PC, PS5 und Switch 2 – der Browser ist das Testfenster und kann jede Stufe zeigen, die sein Renderer hergibt.

## Text-ID des Namens und der Erklärung (data/dialogues.csv).
@export var title_id: String = "ui_quality_0"
@export var hint_id: String = "ui_quality_hint_0"
## Volle Modelle (Gelände, Bauten, Helden) statt der ausgedünnten.
@export var full_models: bool = false
## Faktor auf die Entfernung, bis zu der Teile der Welt ausgearbeitet gezeichnet werden (ZoneLod).
@export var detail_range: float = 1.0
## Pflanzen aus dem vollen Satz statt aus dem sparsamen, und welcher Anteil davon gesetzt wird.
@export var full_plants: bool = false
@export_range(0.05, 1.0) var plants: float = 1.0
## Schatten der Sonne: 0 aus, 1 einfach, 2 weich und weit.
@export_range(0, 2) var shadows: int = 1
## Kantenglättung (Viewport.MSAA_*: 0 aus, 1 = 2×, 2 = 4×, 3 = 8×).
@export_range(0, 3) var msaa: int = 1
## Zusatzlichter (Laternen in Höhlen).
@export var lights: bool = false
## Nur Forward+ (PC, Konsolen): Umgebungsverdeckung und Leuchten; indirektes Licht.
@export var post: bool = false
@export var indirect: bool = false
