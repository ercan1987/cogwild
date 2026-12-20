class_name CharModels
extends Object
## Baut alle Figuren aus Grundformen – runde, knuffige Proportionen und Kulleraugen.
## Jedes Modell schaut nach -Z und steht mit den Füßen auf y=0.
## In meta "parts" liegen die beweglichen Teile für die prozedurale Animation.


static func build(id: String, opt := {}) -> Node3D:
	match id:
		"rusty": return rusty()
		"bruno": return bruno()
		"kurbel": return kurbel()
		"muschel": return muschel()
		"baronin": return baronin()
		"robot": return robot(opt.get("color", Color(0.9, 0.3, 0.3)))
		"pip": return pip_only()
	return rusty()


static func _limb(parent: Node3D, pos: Vector3, r: float, length: float, c, end_r := 0.0, end_c = null, end_scale := Vector3.ONE) -> Node3D:
	var pivot := Node3D.new()
	pivot.position = pos
	parent.add_child(pivot)
	B.mi(B.capsule_mesh(r, length), c if c is Material else B.mat(c), pivot, Vector3(0, -length * 0.5 + r, 0))
	if end_r > 0.0:
		B.sphere(pivot, end_r, end_c if end_c != null else c, Vector3(0, -length + r * 0.6, -end_r * 0.25), end_scale)
	return pivot


# ================================================================== Rustys Familie (Honigdachse) – Pip immer im Rucksack
static func rusty() -> Node3D:
	return _badger({"name": "Rusty", "overalls": Color(0.25, 0.55, 0.3), "neck": B.RED, "pack": Color(0.85, 0.2, 0.15), "scale": 1.0})


static func bruno() -> Node3D:
	return _badger({"name": "Bruno", "overalls": Color(0.2, 0.35, 0.75), "neck": Color(1.0, 0.8, 0.15), "pack": Color(0.25, 0.3, 0.55),
		"scale": 1.16, "helmet": true, "brows": true})


static func _badger(cfg: Dictionary) -> Node3D:
	var root := Node3D.new()
	root.name = cfg.name
	var dark := Color(0.2, 0.18, 0.22)
	var cream := Color(0.96, 0.93, 0.84)
	var ov: Color = cfg.overalls
	var parts := {}
	var sc: float = cfg.scale
	var holder := Node3D.new()
	holder.scale = Vector3.ONE * sc
	root.add_child(holder)
	var body := Node3D.new()
	body.position = Vector3(0, 0.78, 0)
	holder.add_child(body)
	parts.body = body
	B.sphere(body, 0.56, dark, Vector3.ZERO, Vector3(1.05 * (1.08 if sc > 1.0 else 1.0), 1.0, 0.95))
	# Latzhose
	B.cyl(body, 0.56, 0.6, 0.5, ov, Vector3(0, -0.2, 0))
	B.box(body, Vector3(0.12, 0.5, 0.08), ov, Vector3(-0.25, 0.22, -0.47), Vector3(-10, 0, 0))
	B.box(body, Vector3(0.12, 0.5, 0.08), ov, Vector3(0.25, 0.22, -0.47), Vector3(-10, 0, 0))
	B.sphere(body, 0.06, B.GOLD, Vector3(-0.25, 0.04, -0.53))
	B.sphere(body, 0.06, B.GOLD, Vector3(0.25, 0.04, -0.53))
	# Werkzeuggürtel
	B.cyl(body, 0.6, 0.6, 0.1, Color(0.45, 0.28, 0.14), Vector3(0, -0.02, 0))
	B.box(body, Vector3(0.08, 0.35, 0.05), Color(0.7, 0.7, 0.75), Vector3(0.45, -0.12, -0.33), Vector3(0, 30, 15))
	# Halstuch
	B.cone(body, 0.42, 0.3, cfg.neck, Vector3(0, 0.4, -0.05), Vector3(180, 0, 0))
	# Kopf
	var head := Node3D.new()
	head.position = Vector3(0, 0.68, -0.05)
	body.add_child(head)
	parts.head = head
	B.sphere(head, 0.44, dark, Vector3.ZERO, Vector3(1.05, 0.95, 1.0))
	B.sphere(head, 0.45, cream, Vector3(0, 0.12, 0.06), Vector3(1.0, 0.62, 1.02))  # weiße Honigdachs-Kappe
	B.sphere(head, 0.22, Color(0.3, 0.27, 0.3), Vector3(0, -0.1, -0.36), Vector3(1.1, 0.85, 1.3))
	B.sphere(head, 0.09, B.BLACK, Vector3(0, -0.02, -0.62))
	B.box(head, Vector3(0.22, 0.04, 0.05), B.BLACK, Vector3(0, -0.24, -0.5))
	B.sphere(head, 0.12, cream, Vector3(-0.36, 0.28, 0.05))
	B.sphere(head, 0.12, cream, Vector3(0.36, 0.28, 0.05))
	B.eyes(head, Vector3(0, 0.1, -0.33), 0.14, 0.13, 12.0 if cfg.get("brows", false) else 0.0)
	if cfg.get("helmet", false):
		B.sphere(head, 0.48, Color(1.0, 0.8, 0.15), Vector3(0, 0.2, 0.02), Vector3(1.0, 0.55, 1.0))
		B.cyl(head, 0.56, 0.56, 0.05, Color(1.0, 0.8, 0.15), Vector3(0, 0.2, 0.02))
		B.cyl(head, 0.11, 0.11, 0.12, B.mat(Color(1, 1, 0.8), 0.5, 2.0), Vector3(0, 0.4, -0.36), Vector3(-70, 0, 0))
	# Arme & Beine
	var paw := 0.17 if sc <= 1.0 else 0.22
	parts.arm_l = _limb(body, Vector3(-0.55, 0.2, 0), 0.13, 0.62, dark, paw, cream)
	parts.arm_r = _limb(body, Vector3(0.55, 0.2, 0), 0.13, 0.62, dark, paw, cream)
	parts.arm_l.rotation_degrees.z = -18
	parts.arm_r.rotation_degrees.z = 18
	parts.leg_l = _limb(holder, Vector3(-0.26, 0.45, 0), 0.15, 0.45, dark, 0.2, dark, Vector3(1, 0.6, 1.5))
	parts.leg_r = _limb(holder, Vector3(0.26, 0.45, 0), 0.15, 0.45, dark, 0.2, dark, Vector3(1, 0.6, 1.5))
	# Werkzeugkasten-Rucksack
	var pack := Node3D.new()
	pack.position = Vector3(0, 0.25, 0.5)
	body.add_child(pack)
	var pc: Color = cfg.pack
	B.box(pack, Vector3(0.8, 0.55, 0.42), pc, Vector3.ZERO)
	B.box(pack, Vector3(0.84, 0.08, 0.46), pc.darkened(0.3), Vector3(0, 0.26, 0))
	B.box(pack, Vector3(0.84, 0.06, 0.46), Color(0.75, 0.75, 0.8), Vector3(0, -0.1, 0))
	B.sphere(pack, 0.05, B.GOLD, Vector3(0, 0.05, 0.23))
	# Pip im Kasten
	var pip := _pip_model()
	pip.position = Vector3(0, 0.3, 0.02)
	pip.scale = Vector3.ONE / sc
	pack.add_child(pip)
	parts.partner = pip
	var pp: Dictionary = pip.get_meta("parts")
	parts.wing_l = pp.wing_l
	parts.wing_r = pp.wing_r
	parts.partner_head = pp.head
	root.set_meta("parts", parts)
	return root


static func _pip_model() -> Node3D:
	var pip := Node3D.new()
	pip.name = "Pip"
	var parts := {}
	var brown := Color(0.72, 0.45, 0.24)
	B.sphere(pip, 0.22, brown, Vector3(0, 0.05, 0), Vector3(1, 1.1, 1))
	B.sphere(pip, 0.16, Color(0.98, 0.9, 0.75), Vector3(0, 0.0, -0.1), Vector3(1, 1.1, 0.8))
	var head := Node3D.new()
	head.position = Vector3(0, 0.3, -0.02)
	pip.add_child(head)
	parts.head = head
	B.sphere(head, 0.17, brown)
	B.sphere(head, 0.12, Color(0.5, 0.3, 0.16), Vector3(0, 0.1, 0.05))
	B.cone(head, 0.07, 0.24, Color(1.0, 0.75, 0.1), Vector3(0, -0.03, -0.24), Vector3(-90, 0, 0), 8)
	B.eyes(head, Vector3(0, 0.05, -0.12), 0.075, 0.07)
	# Blechflügel
	for s in [-1, 1]:
		var w := Node3D.new()
		w.position = Vector3(0.2 * s, 0.1, 0.02)
		pip.add_child(w)
		B.box(w, Vector3(0.36, 0.05, 0.2), B.shiny(Color(0.78, 0.8, 0.86)), Vector3(0.16 * s, 0, 0))
		B.box(w, Vector3(0.26, 0.05, 0.12), B.shiny(Color(0.6, 0.62, 0.7)), Vector3(0.28 * s, 0.02, 0.06))
		if s < 0:
			parts.wing_l = w
		else:
			parts.wing_r = w
	B.box(pip, Vector3(0.14, 0.04, 0.2), brown, Vector3(0, 0.0, 0.22), Vector3(20, 0, 0))
	pip.set_meta("parts", parts)
	return pip


static func pip_only() -> Node3D:
	var root := Node3D.new()
	var p := _pip_model()
	p.scale = Vector3.ONE * 2.6
	p.position = Vector3(0, 0.3, 0)
	root.add_child(p)
	root.set_meta("parts", {"head": p.get_meta("parts").head})
	return root


# ================================================================== Opa Kurbel (Mentor-Schildkröte)
static func kurbel() -> Node3D:
	var root := Node3D.new()
	var skin := Color(0.55, 0.78, 0.38)
	var parts := {}
	var body := Node3D.new()
	body.position = Vector3(0, 0.6, 0)
	root.add_child(body)
	parts.body = body
	B.sphere(body, 0.8, Color(0.55, 0.38, 0.2), Vector3(0, 0.1, 0.1), Vector3(1.0, 0.72, 1.1))
	B.cyl(body, 0.82, 0.82, 0.12, Color(0.85, 0.7, 0.35), Vector3(0, -0.05, 0.1))
	for k in 5:
		var a := TAU * k / 5.0
		B.sphere(body, 0.22, Color(0.45, 0.3, 0.15), Vector3(cos(a) * 0.45, 0.48, 0.1 + sin(a) * 0.45), Vector3(1, 0.4, 1))
	# Aufziehschlüssel auf dem Panzer
	var key := Node3D.new()
	key.position = Vector3(0, 0.65, 0.15)
	body.add_child(key)
	parts.key = key
	B.cyl(key, 0.05, 0.05, 0.3, B.shiny(B.GOLD), Vector3(0, 0.1, 0))
	B.mi(B.torus_mesh(0.08, 0.17), B.shiny(B.GOLD), key, Vector3(-0.2, 0.3, 0), Vector3(90, 0, 0))
	B.mi(B.torus_mesh(0.08, 0.17), B.shiny(B.GOLD), key, Vector3(0.2, 0.3, 0), Vector3(90, 0, 0))
	var head := Node3D.new()
	head.position = Vector3(0, 0.35, -0.75)
	body.add_child(head)
	parts.head = head
	B.sphere(head, 0.36, skin, Vector3.ZERO, Vector3(1, 0.95, 1.1))
	B.eyes(head, Vector3(0, 0.1, -0.27), 0.12, 0.1)
	for s in [-1, 1]:
		B.mi(B.torus_mesh(0.1, 0.13), B.mat(Color(0.15, 0.1, 0.05)), head, Vector3(0.12 * s, 0.1, -0.33), Vector3(90, 0, 0))
	B.cone(head, 0.18, 0.45, B.WHITE, Vector3(0, -0.4, -0.18), Vector3(180, 0, 0), 10)
	B.sphere(head, 0.2, B.WHITE, Vector3(0, 0.25, 0.1), Vector3(1.3, 0.5, 1))
	for s in [-1, 1]:
		for z in [-0.45, 0.6]:
			B.cyl(root, 0.15, 0.18, 0.4, skin, Vector3(0.55 * s, 0.2, z))
	root.set_meta("parts", parts)
	return root


# ================================================================== Bürgermeister Muschel (Einsiedlerkrebs)
static func muschel() -> Node3D:
	var root := Node3D.new()
	var red := Color(0.95, 0.35, 0.25)
	var parts := {}
	var body := Node3D.new()
	body.position = Vector3(0, 0.45, 0)
	root.add_child(body)
	parts.body = body
	# Schneckenhaus
	for k in 4:
		B.sphere(body, 0.65 - k * 0.13, Color(1.0, 0.82 - k * 0.06, 0.75), Vector3(0, 0.3 + k * 0.28, 0.35 + k * 0.05))
	B.sphere(body, 0.4, red, Vector3(0, 0.0, -0.25), Vector3(1.2, 0.8, 1))
	var head := Node3D.new()
	head.position = Vector3(0, 0.15, -0.45)
	body.add_child(head)
	parts.head = head
	for s in [-1, 1]:
		B.cyl(head, 0.04, 0.04, 0.4, red, Vector3(0.12 * s, 0.25, 0))
	B.eyes(head, Vector3(0, 0.5, 0), 0.13, 0.11)
	B.cyl(head, 0.22, 0.22, 0.35, B.BLACK, Vector3(0, 0.85, 0.05))
	B.cyl(head, 0.33, 0.33, 0.04, B.BLACK, Vector3(0, 0.68, 0.05))
	B.cyl(head, 0.23, 0.23, 0.07, B.RED, Vector3(0, 0.72, 0.05))
	B.mi(B.torus_mesh(0.07, 0.1), B.shiny(B.GOLD), head, Vector3(0.13, 0.5, -0.12), Vector3(90, 0, 0))
	for s in [-1, 1]:
		var claw := Node3D.new()
		claw.position = Vector3(0.48 * s, 0.0, -0.4)
		body.add_child(claw)
		B.sphere(claw, 0.24, red, Vector3.ZERO, Vector3(1, 0.8, 1.3))
		B.cone(claw, 0.12, 0.3, red, Vector3(0.05 * s, 0.08, -0.3), Vector3(-90, 0, 0), 8)
		if s < 0:
			parts.arm_l = claw
		else:
			parts.arm_r = claw
	for s in [-1, 1]:
		for k in 3:
			B.cyl(root, 0.04, 0.05, 0.5, red, Vector3(0.38 * s, 0.2, -0.2 + k * 0.2), Vector3(0, 0, 35 * s))
	root.set_meta("parts", parts)
	return root


# ================================================================== Baronin von Rost (Bösewichtin)
static func baronin() -> Node3D:
	var root := Node3D.new()
	var parts := {}
	var body := Node3D.new()
	body.position = Vector3(0, 0.9, 0)
	root.add_child(body)
	parts.body = body
	var metal_dark := B.shiny(Color(0.18, 0.2, 0.26))
	B.sphere(body, 0.6, metal_dark, Vector3.ZERO, Vector3(0.9, 1.1, 0.9))
	B.sphere(body, 0.45, B.shiny(Color(0.9, 0.9, 0.95)), Vector3(0, -0.1, -0.25), Vector3(1, 1.1, 0.7))
	var head := Node3D.new()
	head.position = Vector3(0, 0.8, -0.05)
	body.add_child(head)
	parts.head = head
	B.sphere(head, 0.4, metal_dark)
	B.cone(head, 0.12, 0.55, B.shiny(Color(0.55, 0.58, 0.62)), Vector3(0, -0.05, -0.55), Vector3(-90, 0, 0), 8)
	B.eyes(head, Vector3(0, 0.08, -0.3), 0.14, 0.12, 25)
	B.mi(B.torus_mesh(0.1, 0.14), B.shiny(B.GOLD), head, Vector3(0.14, 0.08, -0.43), Vector3(90, 0, 0))
	# Rostkrone
	B.cyl(head, 0.3, 0.3, 0.12, B.mat(B.RUST), Vector3(0, 0.38, 0))
	for k in 5:
		var a := TAU * k / 5.0
		B.cone(head, 0.07, 0.22, B.mat(B.RUST), Vector3(cos(a) * 0.26, 0.54, sin(a) * 0.26))
	for s in [-1, 1]:
		var w := Node3D.new()
		w.position = Vector3(0.55 * s, 0.1, 0.1)
		body.add_child(w)
		B.box(w, Vector3(0.7, 0.1, 0.45), metal_dark, Vector3(0.3 * s, -0.1, 0), Vector3(0, 0, -30 * s))
		if s < 0:
			parts.arm_l = w
		else:
			parts.arm_r = w
	B.box(body, Vector3(0.3, 0.08, 0.9), metal_dark, Vector3(0, -0.4, 0.7), Vector3(-25, 0, 0))
	for s in [-1, 1]:
		B.cyl(root, 0.05, 0.05, 0.4, B.mat(B.RUST), Vector3(0.2 * s, 0.2, 0))
	root.set_meta("parts", parts)
	return root


# ================================================================== Aufzieh-Roboter (5 pro Welt)
static func robot(c: Color) -> Node3D:
	var root := Node3D.new()
	var parts := {}
	var body := Node3D.new()
	body.position = Vector3(0, 0.45, 0)
	root.add_child(body)
	parts.body = body
	var m := B.shiny(c)
	B.cyl(body, 0.3, 0.34, 0.5, m)
	B.cyl(body, 0.36, 0.36, 0.06, B.shiny(Color(0.85, 0.85, 0.9)), Vector3(0, -0.25, 0))
	var head := Node3D.new()
	head.position = Vector3(0, 0.45, 0)
	body.add_child(head)
	parts.head = head
	B.box(head, Vector3(0.55, 0.4, 0.45), m)
	B.box(head, Vector3(0.45, 0.28, 0.05), B.mat(Color(0.1, 0.15, 0.2)), Vector3(0, 0, -0.23))
	for s in [-1, 1]:
		B.sphere(head, 0.07, B.mat(Color(0.6, 1.0, 1.0), 0.5, 2.5), Vector3(0.1 * s, 0.03, -0.26))
	B.cyl(head, 0.02, 0.02, 0.3, B.mat(B.BLACK), Vector3(0, 0.35, 0))
	B.sphere(head, 0.07, B.mat(Color(1, 0.3, 0.3), 0.5, 2.0), Vector3(0, 0.52, 0))
	var key := Node3D.new()
	key.position = Vector3(0, 0.05, 0.35)
	body.add_child(key)
	parts.key = key
	B.cyl(key, 0.04, 0.04, 0.2, B.shiny(B.GOLD), Vector3.ZERO, Vector3(90, 0, 0))
	B.mi(B.torus_mesh(0.05, 0.12), B.shiny(B.GOLD), key, Vector3(-0.13, 0, 0.12), Vector3(0, 0, 90))
	B.mi(B.torus_mesh(0.05, 0.12), B.shiny(B.GOLD), key, Vector3(0.13, 0, 0.12), Vector3(0, 0, 90))
	for s in [-1, 1]:
		var arm := Node3D.new()
		arm.position = Vector3(0.36 * s, 0.1, 0)
		body.add_child(arm)
		B.cyl(arm, 0.05, 0.05, 0.35, B.shiny(Color(0.8, 0.8, 0.85)), Vector3(0, -0.15, 0))
		B.sphere(arm, 0.09, m, Vector3(0, -0.33, 0))
		if s < 0:
			parts.arm_l = arm
		else:
			parts.arm_r = arm
	for s in [-1, 1]:
		B.box(root, Vector3(0.16, 0.2, 0.24), B.shiny(Color(0.3, 0.3, 0.35)), Vector3(0.14 * s, 0.1, 0))
	root.set_meta("parts", parts)
	return root
