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
	col = mix(col * dark_tint.rgb, col, smoothstep(0.15, 0.85, COLOR.r));
	float moss = COLOR.g * moss_amount * smoothstep(-0.2, 0.5, n.y + 0.35 * (texture(moss_tex, uy * 2.0).g - 0.5));
	col = mix(col, texture(moss_tex, uy * 1.7).rgb * moss_tint.rgb, clamp(moss, 0.0, 1.0));
	col *= 1.0 - wet_dark * COLOR.b;
	ALBEDO = col;
	ROUGHNESS = mix(0.95, 0.45, COLOR.b);
	SPECULAR = 0.25;
	EMISSION += toon_rim(NORMAL, VIEW) * ALBEDO;
}
