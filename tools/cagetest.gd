extends Node
func _ready():
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().create_timer(1.0).timeout
	var main = Game.main
	Game.wipe(); Game.learn("pound")
	main.in_title = false
	main._load_world("level1", "start")
	await get_tree().create_timer(1.0).timeout
	for i in 10:
		if main.in_dialogue: main._advance()
	var p = main.player
	p.teleport(main.world.at(-48, 50, 3.0), 0.0)
	p._enter(p.S.POUND_SPIN)
	await get_tree().create_timer(2.5).timeout
	print("in_dialogue ", main.in_dialogue, " line ", main.line_i, " paused ", get_tree().paused)
	for i in 20:
		print("iter ", i, " in_dlg ", main.in_dialogue, " line ", main.line_i, " typing ", main.typing)
		if not main.in_dialogue: break
		main._advance()
		main._advance()
		await get_tree().process_frame
	print("after: in_dialogue ", main.in_dialogue, " bruno ", Game.flag("bruno_free"))
	get_tree().quit()
