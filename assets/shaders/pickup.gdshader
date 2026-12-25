shader_type spatial;
// Sammelobjekt (Gold-Zahnrad): leuchtet aus sich heraus statt Licht und Schatten der Umgebung anzunehmen – so hebt es sich überall
// ab. Oben hell, unten satt, heller Rand, pulsiert. Die dunkle Kontur kommt als zweite Lage (pickup_outline.gdshader).
render_mode unshaded, cull_disabled;

uniform vec4 core : source_color = vec4(1.0, 0.78, 0.08, 1.0);
uniform vec4 bright : source_color = vec4(1.0, 0.98, 0.72, 1.0);
uniform vec4 deep : source_color = vec4(0.86, 0.42, 0.02, 1.0);
uniform float pulse_speed = 4.0;
uniform float boost = 1.15;

void fragment() {
	vec3 n = FRONT_FACING ? NORMAL : -NORMAL;
	float up = (INV_VIEW_MATRIX * vec4(n, 0.0)).y * 0.5 + 0.5;
	float rim = pow(1.0 - clamp(dot(n, VIEW), 0.0, 1.0), 2.0);
	vec3 col = mix(deep.rgb, core.rgb, smoothstep(0.15, 0.55, up));
	col = mix(col, bright.rgb, clamp(smoothstep(0.7, 0.95, up) * 0.8 + rim * 0.7, 0.0, 1.0));
	ALBEDO = col * (boost + 0.22 * sin(TIME * pulse_speed));
}
