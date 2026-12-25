shader_type spatial;
// Wasserkrone: Kelch mit gezackter Oberkante, weiß mit blauem Saum, damit sie auch auf hellem Wasser zu sehen ist.
// UV.x läuft einmal um den Kelch, UV.y von unten (0) nach oben (1). Größe und "fade" steuert ein Tween.
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;

uniform vec4 tint : source_color = vec4(1.0);
uniform vec4 rim : source_color = vec4(0.30, 0.68, 0.94, 1.0);
uniform float fade : hint_range(0.0, 1.0) = 1.0;
uniform float lobes = 7.0;

void fragment() {
	float a = UV.x * lobes;
	float lobe = abs(sin(a * PI));                                 // Zacken
	float ragged = 0.62 + 0.38 * sin(floor(a) * 2.4 + 1.3);        // ungleich hohe Zacken
	float top = 0.36 + 0.64 * sqrt(lobe) * ragged;
	float body = 1.0 - smoothstep(top - 0.05, top, UV.y);
	float edge = smoothstep(top - 0.24, top - 0.07, UV.y);          // blauer Saum unter der Kante
	float foot = smoothstep(0.0, 0.10, UV.y);
	ALBEDO = mix(tint.rgb, rim.rgb, edge * 0.85);
	ALPHA = body * foot * fade * tint.a;
}
