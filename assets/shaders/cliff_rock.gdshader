shader_type spatial;
// Gemalter Fels (Klippen, Brocken, Wegplatten): Steinmuster ohne UVs von drei Seiten aufgelegt, mit Normalen für die Fugen.
// Punktfarbe des Netzes: R = Helligkeit (Sockel und Stellen unter der Grasdecke dunkler), G = Moos, B = Nässe an der Wasserlinie.

#include "res://assets/shaders/toon.gdshaderinc"

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform float tile_size = 4.2;                       // so viele Meter deckt eine Kachel
uniform float normal_strength : hint_range(0.0, 2.0) = 1.0;
uniform vec4 tint : source_color = vec4(1.0);
uniform vec4 dark_tint : source_color = vec4(0.66, 0.52, 0.48, 1.0);    // Farbe der dunklen Stellen: warm statt grau
uniform vec4 moss_tint : source_color = vec4(0.80, 0.78, 0.50, 1.0);
uniform float moss_amount : hint_range(0.0, 1.0) = 1.0;
uniform float wet_dark : hint_range(0.0, 1.0) = 0.35;
// Für sehr große Wände (der Berg): 0 = aus. macro_size = Meter je Fleck, in denen der Fels heller und dunkler wird (sonst wirkt
// das Steinmuster über hunderte Meter gleichförmig); band_height = Höhe der Gesteinsbänke, zwischen denen dunkle Fugen laufen.
uniform float macro_size = 0.0;
uniform float macro_amount : hint_range(0.0, 1.0) = 0.5;
uniform float band_height = 0.0;
uniform float band_dark : hint_range(0.0, 1.0) = 0.45;

varying vec3 wpos;
varying vec3 wnorm;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnorm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 w = pow(abs(wnorm), vec3(5.0));
	w /= (w.x + w.y + w.z);
	vec2 ux = wpos.zy / tile_size, uy = wpos.xz / tile_size, uz = wpos.xy / tile_size;
	vec3 col = texture(albedo_tex, ux).rgb * w.x + texture(albedo_tex, uy).rgb * w.y + texture(albedo_tex, uz).rgb * w.z;
	// Normalen der drei Auflagen in die Welt drehen und mischen
	vec3 tx = texture(normal_tex, ux).xyz * 2.0 - 1.0;
	vec3 ty = texture(normal_tex, uy).xyz * 2.0 - 1.0;
	vec3 tz = texture(normal_tex, uz).xyz * 2.0 - 1.0;
	tx.xy *= normal_strength; ty.xy *= normal_strength; tz.xy *= normal_strength;
	vec3 nx = vec3(tx.z * sign(wnorm.x), tx.y, tx.x);
	vec3 ny = vec3(ty.x, ty.z * sign(wnorm.y), ty.y);
	vec3 nz = vec3(tz.x, tz.y, tz.z * sign(wnorm.z));
	vec3 n = normalize(nx * w.x + ny * w.y + nz * w.z + wnorm);
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	col *= tint.rgb;
	if (macro_size > 0.0) {
		vec2 um = (abs(wnorm.y) > 0.6) ? wpos.xz : vec2(wpos.x + wpos.z, wpos.y * 1.6);
		float fleck = texture(albedo_tex, um / macro_size).g + texture(albedo_tex, um / (macro_size * 2.7) + vec2(0.37, 0.11)).g;
		// stellenweise dreimal so große Steine: Das bricht das gleichmäßige Raster
		float gross = smoothstep(0.66, 0.86, fleck + 0.35 * sin(wpos.y * 0.21 + wpos.x * 0.05));
		vec3 riesen = texture(albedo_tex, ux / 2.9).rgb * w.x + texture(albedo_tex, uy / 2.9).rgb * w.y + texture(albedo_tex, uz / 2.9).rgb * w.z;
		col = mix(col, riesen * tint.rgb, gross);
		col *= clamp(1.0 + macro_amount * (fleck - 0.74) * 2.0, 0.62, 1.12);
	}
	if (band_height > 0.0) {
		float lage = wpos.y / band_height + 0.30 * sin(wpos.x * 0.083 + wpos.z * 0.047) + 0.22 * sin(wpos.z * 0.071 - wpos.x * 0.029 + 1.7);
		float fuge = 1.0 - smoothstep(0.0, 0.07, abs(fract(lage) - 0.5));
		col *= 1.0 - band_dark * fuge * (1.0 - smoothstep(0.55, 0.8, abs(wnorm.y)));
	}
	col = mix(col * dark_tint.rgb, col, smoothstep(0.15, 0.85, COLOR.r));
	float moss = COLOR.g * moss_amount * smoothstep(-0.2, 0.5, n.y + 0.35 * (texture(moss_tex, uy * 2.0).g - 0.5));
	col = mix(col, texture(moss_tex, uy * 1.7).rgb * moss_tint.rgb, clamp(moss, 0.0, 1.0));
	col *= 1.0 - wet_dark * COLOR.b;
	ALBEDO = col;
	ROUGHNESS = mix(0.95, 0.45, COLOR.b);
	SPECULAR = 0.25;
	EMISSION += toon_rim(NORMAL, VIEW) * ALBEDO;
}
