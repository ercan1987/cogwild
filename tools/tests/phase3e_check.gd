extends Node
## Phase-3e-Prüfung (nur lokal): Boss Kapitän Rostzange und kompletter Durchlauf aller 10 Zahnräder von Welt 1.
var results: Array[String] = []
var fails: int = 0
var p: Player
var rig: CameraRig
var lv: Node3D
var talked: Dictionary = {"started": 0, "finished": 0}

func _ok(name: String, cond: bool, info: String) -> void:
	results.append("%s  %s  –  %s" % ["OK    " if cond else "FEHLER", name, info])
	if not cond: fails += 1

func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _act(action: StringName, pressed: bool) -> void:
	var ev: InputEventAction = InputEventAction.new(); ev.action = action; ev.pressed = pressed
	Input.parse_input_event(ev)

func _tap(action: StringName) -> void:
	_act(action, true); await _wait(0.08); _act(action, false); await _wait(0.1)

func _ready() -> void:
	EventBus.dialogue_started.connect(func(_s: Node) -> void: talked.started += 1)
	EventBus.dialogue_finished.connect(func(_s: Node) -> void: talked.finished += 1)
	_run.call_deferred()

func N(path: String) -> Node3D:
	return lv.get_node_or_null(path) as Node3D

func _put(pos: Vector3, facing: float = 0.0, settle: float = 0.35) -> void:
	p.global_position = pos; p.velocity = Vector3.ZERO; p.facing = facing
	await _wait(settle)

func _free() -> void:  # warten bis kein Dialog/Jubel mehr sperrt, Dialoge durchklicken
	for i in 80:
		if not p.input_locked: return
		await _tap(&"jump"); await _wait(0.15)

func _hit_near(node: Node3D, kind: StringName = &"attack") -> void:
	var at: Vector3 = node.global_position + Vector3(0, 0.3, 1.4)
	await _put(at, 0.0, 0.25)
	p.facing = atan2(-(node.global_position.x - at.x), -(node.global_position.z - at.z))
	if kind == &"ram":
		_act(&"crouch", true); await _wait(0.05); await _tap(&"attack"); await _wait(0.45); _act(&"crouch", false)
	else:
		await _tap(&"attack"); await _wait(0.65)      # ein Hieb der Schlagfolge dauert 0,57 s (vorher 0,35 s)

func _grab(gear: Node3D) -> void:
	if gear == null or not is_instance_valid(gear):
		await _free()
		return  # schon beim Lösen eingesammelt
	await _put(gear.global_position - Vector3(0, 1.0, 0), 0.0, 0.3)
	await _free()

func _run() -> void:
	lv = (load("res://scenes/levels/klapperklippen.tscn") as PackedScene).instantiate()
	add_child(lv)
	p = lv.get_node("Player"); rig = lv.get_node("CameraRig")
	await _wait(1.0)
	var gears: Callable = func() -> int: return GameState.count(&"gear")
	# 1 Windmühlen-Gipfel
	await _put(N("Muehle/Ausguck").global_position + Vector3(0, 0.5, 0)); await _grab(N("Muehle/MuehlenZahnrad"))
	# 9 Käferplage
	for i in 5:
		var b: Node = lv.get_node_or_null("Hafen/Kaeferplage/Kaefer%d" % i)
		for k in 3:
			if b == null or not is_instance_valid(b) or (b as EnemyBase).is_defeated: break
			await _hit_near(b as Node3D)
		GameState.heal_full()
	await _wait(0.8); await _grab(N("Hafen/KaeferZahnrad"))
	# 2 Roboter-Rettung
	for path: String in ["Strand/Roboter1", "Hafen/Roboter2", "Wiese/Roboter3", "Unterwelt/Roboter4", "Hoehle/Roboter5"]:
		await _hit_near(N(path))
	await _wait(1.5); await _grab(N("Strand/RoboterZahnrad"))
	# 3 Bonus-Fass
	var barrel: BonusBarrel = N("Strand/BonusFass") as BonusBarrel
	await _hit_near(barrel)
	for c: Node in barrel.get_children():
		if c is Collectible: await _put((c as Node3D).global_position - Vector3(0, 0.8, 0), 0.0, 0.12)
	await _wait(0.5); await _grab(N("Strand/BonusZahnrad"))
	# Bruno befreien (Ramm-Faust)
	var cage: BrunoCage = N("Wiese/BrunosKaefig") as BrunoCage
	await _put(cage.hit_position() + Vector3(0, 2.5, 0) - cage.global_basis.z * 0.8, 0.0, 0.15)
	await _tap(&"crouch"); await _wait(2.2); await _free()
	_ok("Bruno befreit -> Ramm-Faust", GameState.has_ability(&"ram_fist"), "")
	# 5 Schatzkarte
	await _hit_near(N("Wiese/Buddel2"), &"ram"); await _wait(0.6); await _grab(N("Wiese/SchatzZahnrad"))
	# 6 Schwebende Insel
	await _grab(N("Himmel/InselZahnrad"))
	# 7 Zielscheiben (Muttern)
	for i in 3:
		var tgt: HitTarget = N("Klippe/Scheibe%d" % i) as HitTarget
		var nut: NutProjectile = (load("res://scenes/gameplay/projectiles/nut.tscn") as PackedScene).instantiate()
		lv.add_child(nut)
		var from: Vector3 = tgt.hit_position() + Vector3(0, 1.0, 10)
		nut.launch(from, (tgt.hit_position() - from).normalized() * 30.0 + Vector3.UP * 0.4, p)
		await _wait(0.6)
	await _wait(0.6); await _grab(N("Klippe/KlippenZahnrad"))
	# 10 Leuchtturm
	var crank: Crank = N("Hafen/LeuchtturmKurbel") as Crank
	for i in 3:
		await _put(crank.global_position + crank.global_basis.z * 1.6 + Vector3.UP * 0.3, crank.global_rotation.y, 0.25)
		_act(&"crouch", true); await _wait(0.05); await _tap(&"attack"); await _wait(0.45); _act(&"crouch", false)
	await _wait(1.0)
	await _put(N("Hafen/Stufen/Stufe13").global_position + Vector3.UP * 0.3, 0.0, 0.3)
	await _grab(N("Hafen/LeuchtturmZahnrad"))
	# 4 Wrack-Truhe (Torpedo)
	var chest: TreasureChest = N("See_Zone/Wrack/Truhe") as TreasureChest
	await _put(chest.global_position + Vector3(0, 9.0, 0), 0.0, 1.2)
	await _tap(&"crouch")
	var at: Vector3 = chest.global_position + Vector3(0, 0.4, 0) - chest.global_basis.z * -2.2
	p.global_position = at; p.velocity = Vector3.ZERO
	p.facing = atan2(-(chest.global_position.x - at.x), -(chest.global_position.z - at.z))
	await _wait(0.1)
	await _tap(&"attack"); await _wait(0.6)
	_ok("Torpedo öffnet Wrack-Truhe", chest.is_completed, "Zustand %s" % p.state_machine.state_name())
	await _grab(N("See_Zone/Wrack/WrackZahnrad"))
	# 8 Boss
	var boss: BossRostzange = N("Hafen/Rostzange") as BossRostzange
	var was_waiting: bool = boss.state == BossRostzange.S.WAIT
	await _put(boss.center + Vector3(-6, 0.3, 0), 0.0, 0.6)
	_ok("Boss-Intro startet beim Betreten der Arena", was_waiting and boss.state == BossRostzange.S.TALK, "Zustand %d" % boss.state)
	await _free()
	var pounds: int = 0
	for loop in 900:
		GameState.heal_full()
		if boss.state == BossRostzange.S.DONE: break
		if boss.vulnerable:
			await _put(boss.center + Vector3(0, 30, 0), 0.0, 0.05)  # erst raus aus der Trefferzone
			p.global_position = boss.hit_position() + Vector3(0, 3.0, 0); p.velocity = Vector3.ZERO
			p.state_machine.transition_to(&"Air")  # versetzt = in der Luft (sonst zählt Ducken noch als Boden-Ducken)
			await _wait(0.03)
			await _tap(&"crouch"); await _wait(0.5)
			if p.is_on_floor() and p.global_position.y > boss.global_position.y + 2.0:
				await _tap(&"jump"); await _wait(0.25); await _tap(&"crouch"); await _wait(0.5)
			pounds += 1
		else:
			await _put(boss.center + Vector3(-9, 0.3, 0), 0.0, 0.1)
	_ok("Boss besiegt (3 Phasen)", boss.state == BossRostzange.S.DONE, "%d Stampfer, Phase %d" % [pounds, boss.phase])
	await _free(); await _wait(0.5)
	await _grab(N("Hafen/BossZahnrad"))
	_ok("ALLE 10 ZAHNRÄDER", gears.call() == 10, "%d / 10" % gears.call())
	print("==== PHASE 3e ====")
	for r: String in results: print(r)
	print("Fehlgeschlagen: %d" % fails)
	get_tree().quit()
