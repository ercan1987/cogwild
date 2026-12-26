class_name AnimRules
extends RefCounted
## Welche Animation passt zur Lage der Spielfigur? Reine Auswahl ohne eigenes Gedächtnis: PlayerAnimator fragt beim Zustandswechsel
## (entry) und danach laufend (living) und spielt, was hier herauskommt. Die Schwellen dafür stehen als @export am PlayerAnimator.

const LOOPING: Array[StringName] = [
	&"Idle", &"Crouch", &"Sneak", &"Walk", &"Run", &"Fall", &"Flutter", &"Fly", &"FlyGlide", &"Roll", &"Peck", &"Cheer", &"Swim", &"SwimIdle", &"Dive", &"DiveIdle", &"Torpedo",
	&"Launch", &"Climb", &"ClimbIdle", &"Slide", &"Hang", &"CarryIdle", &"CarryWalk", &"CarryRun", &"Talk", &"TalkOdette",
]
## Zustände mit genau einer Animation.
const STATE_ANIMS: Dictionary[StringName, StringName] = {
	&"Flutter": &"Flutter", &"Flight": &"FlyStart", &"Salto": &"Salto", &"ClawAttack": &"Claw", &"Roll": &"Roll", &"AirPeck": &"Peck", &"GroundPound": &"Pound", &"Hurt": &"Hurt",
	&"Slide": &"Slide", &"Zipline": &"Hang", &"Torpedo": &"Torpedo", &"RamFist": &"Ram",
}
const GROUND: Array[StringName] = [&"Idle", &"Move"]
const RUNS: Array[StringName] = [&"Run", &"CarryRun"]
const TALKS: Array[StringName] = [&"Talk", &"TalkOdette"]   # nach Sprecher: 0 = Marlo, 1 = Odette


## Animation beim Eintritt in einen Zustand.
static func entry(a: PlayerAnimator, state: StringName) -> StringName:
	if STATE_ANIMS.has(state):
		return STATE_ANIMS[state]
	if state == &"Air" and a.player.motor.control_lock_t <= a.launch_min_lock:
		return &"Jump" if a.player.velocity.y > 0.0 else &"Fall"
	return living(a, state, a.current())


## Laufende Wahl in Zuständen mit mehreren Fassungen; "" = die laufende Animation bleibt.
static func living(a: PlayerAnimator, state: StringName, current: StringName) -> StringName:
	var p: Player = a.player
	match state:
		&"Idle", &"Move":
			return ground(a, state, current)
		&"Swim":
			return &"Swim" if p.motor.horizontal_velocity().length() > a.still_speed else &"SwimIdle"
		&"Dive":
			return &"Dive" if p.velocity.length() > a.still_speed else &"DiveIdle"
		&"Climb":
			return &"Climb" if a.climb_speed > 0.05 else &"ClimbIdle"
		&"Air":
			return air(a, current)
		&"Flight":   # erst zupacken (FlyStart läuft einmal durch), dann kräftig schlagen beim Steigen und gleiten beim Sinken
			return &"" if current == &"FlyStart" else (&"Fly" if p.held(&"jump") else &"FlyGlide")
	return &""


## Am Boden: Stehen, Ducken, Schleichen, Gehen, Laufen – mit Gegenstand die Trage-Fassungen, im Gespräch die Gesten.
static func ground(a: PlayerAnimator, state: StringName, current: StringName) -> StringName:
	var p: Player = a.player
	var fast: bool = p.motor.horizontal_velocity().length() > (a.walk_below if current in RUNS else a.run_above)
	if p.carrying:
		return &"CarryIdle" if state == &"Idle" else (&"CarryRun" if fast else &"CarryWalk")
	var ducked: bool = p.held(&"crouch")
	if state == &"Idle":
		if ducked:
			return &"Crouch"
		return TALKS[a.talker] if a.talker >= 0 else &"Idle"
	if ducked:
		return &"Sneak"
	return &"Run" if fast else &"Walk"


## In der Luft: Flug aus der Kanone, solange die Steuerung noch gesperrt ist; sonst geht der Sprung in den Fall über, sobald es abwärts geht.
static func air(a: PlayerAnimator, current: StringName) -> StringName:
	var p: Player = a.player
	if p.motor.control_lock_t > a.launch_min_lock:
		return &"Launch"
	if current == &"Fall":
		return &""
	return &"Fall" if current == &"Launch" or p.velocity.y < -1.0 else &""


## Abspieltempo passend zur Geschwindigkeit der Figur.
static func speed(a: PlayerAnimator, current: StringName) -> float:
	var v: float = a.player.motor.horizontal_velocity().length()
	match current:
		&"Run", &"CarryRun":
			return clampf(v / a.run_anim_speed, 0.65, 1.3)
		&"Walk", &"CarryWalk":
			return clampf(v / a.walk_anim_speed, 0.5, 1.75)
		&"Sneak":
			return clampf(v / a.sneak_anim_speed, 0.4, 1.4)
		&"Climb":
			return clampf(a.climb_speed, 0.4, 1.5)
	return 1.0
