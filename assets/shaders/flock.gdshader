shader_type spatial;
// Kleine Flatterer als MultiMesh (src/visual/flock.gd): Schmetterlinge, die um ihren Platz tanzen, oder Möwen, die im Kreis ziehen.
// Das Netz liegt flach: Flügel entlang x (UV.x = -1 linke Spitze, 0 Rumpf, 1 rechte Spitze), Nase nach +z. Je Tier stehen in
// INSTANCE_CUSTOM ein Zufallswert für den Takt (r) und einer für das Tempo (g); die Farbe kommt je Tier dazu.
render_mode unshaded, cull_disabled, shadows_disabled;

uniform float flap_speed = 16.0;                       // Flügelschläge: Bogenmaß je Sekunde
uniform float flap_angle : hint_range(0.0, 1.5) = 1.0; // wie weit die Flügel ausschlagen
uniform float roam = 1.1;                              // Schmetterling: so weit tanzt er um seinen Platz (m)
uniform float roam_speed = 0.6;
uniform float circle = 0.0;                            // Möwe: Radius des Kreisflugs (0 = kein Kreis)

void vertex() {
	float id = INSTANCE_CUSTOM.r * 6.283;
	float pace = 0.7 + INSTANCE_CUSTOM.g * 0.6;
	float t = TIME * pace;
	float beat = sin(TIME * flap_speed * pace + id) * flap_angle;
	vec3 v = VERTEX;
	float tip = abs(UV.x);
	v.y += tip * sin(beat) * abs(v.x);
	v.x *= mix(1.0, cos(beat), tip);
	if (circle > 0.0) {
		float ang = t * roam_speed + id;
		float c = cos(-ang), s = sin(-ang);
		v = vec3(v.x * c + v.z * s, v.y + 1.2 * sin(t * 0.5 + id * 2.0), -v.x * s + v.z * c);
		v += vec3(cos(ang), 0.0, sin(ang)) * circle;
	} else {
		float turn = t * roam_speed * 1.7 + id;
		float c = cos(turn), s = sin(turn);
		v = vec3(v.x * c + v.z * s, v.y, -v.x * s + v.z * c);
		v += vec3(sin(t * roam_speed + id) * roam, 0.45 + 0.35 * sin(t * 1.7 + id * 2.0), cos(t * roam_speed * 0.8 + id * 1.3) * roam);
	}
	VERTEX = v;
}

void fragment() {
	ALBEDO = COLOR.rgb;
}
