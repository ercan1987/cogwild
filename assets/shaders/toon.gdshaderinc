// Comic-Licht für die Landschaft: Das Licht der Sonne fällt in zwei weichen Stufen statt als glatter Verlauf, dazu bekommt jede
// Form einen hellen Rand (Gegenlicht). Einbinden mit #include; im fragment() am Ende: EMISSION += toon_rim(NORMAL, VIEW) * ALBEDO;
uniform float toon_soft : hint_range(0.01, 0.5) = 0.09;      // Breite der Übergänge zwischen den Stufen
uniform float toon_mid : hint_range(0.0, 1.0) = 0.58;        // Helligkeit der mittleren Stufe
uniform float toon_wrap : hint_range(0.0, 1.0) = 0.0;        // Licht greift um die Form herum (Laub)
uniform vec4 rim_color : source_color = vec4(1.0, 0.96, 0.82, 1.0);
uniform float rim_strength : hint_range(0.0, 2.0) = 0.45;

vec3 toon_rim(vec3 n, vec3 v) {
	float edge = pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 3.0);
	return rim_color.rgb * edge * rim_strength;
}

void light() {
	float ndl = (dot(NORMAL, LIGHT) + toon_wrap) / (1.0 + toon_wrap);
	float band = toon_mid * smoothstep(-toon_soft, toon_soft, ndl - 0.03) + (1.0 - toon_mid) * smoothstep(0.42 - toon_soft, 0.42 + toon_soft, ndl);
	DIFFUSE_LIGHT += band * ATTENUATION * LIGHT_COLOR / PI;
}
