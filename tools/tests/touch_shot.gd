extends Node
## Bildschirmfoto der Touch-Steuerung (nur lokal, mit Bildausgabe): Stick gedrückt, Benutzen-Knopf aktiv.

func _ready() -> void:
	_run.call_deferred()

func _run() -> void:
	var lv: Node3D = (load("res://scenes/levels/moorprobe.tscn") as PackedScene).instantiate()
	add_child(lv)
	var p: Player = lv.get_node("Player")
	await get_tree().create_timer(0.8).timeout
	p.global_position = (lv.get_node("Dorf/Kurbel") as Node3D).global_position + Vector3(0, 0.3, -1.2)
	var tc: TouchControls = lv.get_node("Hud/TouchControls")
	tc.visible = true
	var h: float = tc.size.y
	tc.stick.begin(Vector2(h * 0.3, h * 0.72)); tc.stick.move(Vector2(h * 0.3 + 50, h * 0.72 - 30), tc.config.stick_radius * h)
	tc.buttons[0].hold(7, 0)
	await get_tree().create_timer(1.0).timeout
	tc.buttons[0].release(7)
	await get_tree().create_timer(0.1).timeout
	get_viewport().get_texture().get_image().save_png("/tmp/m0/touch.png")
	get_tree().quit()
