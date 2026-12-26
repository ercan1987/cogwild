class_name AudioConfig
extends Resource
## Lautstärken und Zuordnungen für den Klang (Dateinamen ohne Endung aus assets/audio/…).

@export_range(-40.0, 6.0) var music_db: float = -12.0
@export_range(-40.0, 6.0) var sfx_db: float = -6.0
@export_range(-40.0, 6.0) var jingle_db: float = -4.0
@export_range(-40.0, 6.0) var voice_db: float = -8.0
@export var crossfade_time: float = 1.5
@export var duck_db: float = -14.0          ## Musik leiser während Jingles
@export var voices_per_speaker: int = 6
## Spieler-Zustand -> Geräusch beim Betreten
@export var state_sfx: Dictionary = {
	&"Salto": "highjump", &"Flutter": "flutter", &"Flight": "flutter", &"GroundPound": "pound_start", &"Roll": "roll",
	&"AirPeck": "peck", &"ClawAttack": "swipe", &"RamFist": "swipe", &"Swim": "splash", &"Dive": "swim",
	&"Hurt": "hurt", &"Climb": "tag", &"Zipline": "spring", &"Torpedo": "swim", &"Cannon": "barrel"}
## Sammelobjekt -> Geräusch
@export var pickup_sfx: Dictionary = {&"screw": "screw", &"oil_can": "oil", &"honey": "oil", &"clock_key": "menu_ok", &"robot": "menu_ok"}
## Sprecher (aus dialogues.csv) -> Stimmen-Datei-Präfix
@export var voices: Dictionary = {"Pip": "voice_pip", "Odette": "voice_pip", "Rusty": "voice_rusty", "Marlo": "voice_rusty", "Bruno": "voice_bruno", "Kurbel": "voice_kurbel",
	"Muschel": "voice_muschel", "Baronin": "voice_baronin", "Robbi": "voice_robot", "Schleusenwärter": "voice_kurbel",
	"Fischer Quak": "voice_muschel", "Laternenmacherin Motte": "voice_baronin"}
