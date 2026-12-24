// Weiches Figurenlicht: Licht läuft um die Form herum (Wrap), Schatten bleiben farbig,
// Gegenlicht lässt die Haarspitzen aufleuchten.
uniform float wrap : hint_range(0.0, 1.0) = 0.38;
uniform vec3 backlight_color : source_color = vec3(1.0, 0.74, 0.45);
uniform float backlight : hint_range(0.0, 3.0) = 1.1;

vec3 soft_diffuse(vec3 n, vec3 l, vec3 v, vec3 light_color, float atten, float fuzz) {
	float w = clamp((dot(n, l) + wrap) / (1.0 + wrap), 0.0, 1.0);
	float edge = pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 3.0);
	float from_behind = clamp(dot(-l, v) * 0.5 + 0.5, 0.0, 1.0);
	return light_color * (w * w * atten / PI + backlight_color * edge * from_behind * backlight * fuzz * (0.35 + 0.65 * atten) / PI);
}
