shader_type spatial;
// Requisiten (Boot, Pfosten, Mühle, Leuchtturm, Zahnräder, Hütten): gemalte Punktfarbe, darüber je nach Baustoff ein gemaltes Muster
// von drei Seiten. Vierter Kanal der Punktfarbe = Baustoff: 0 Holz, 0.25 Stein und Putz, 0.5 Stoff und glatte Farbe, 0.75 Dach,
// 1 Metall (Messing).
render_mode cull_disabled;

#include "res://assets/shaders/toon.gdshaderinc"

uniform sampler2D grain_tex : source_color, filter_linear_mipmap, repeat_enable;      // Holzmaserung
uniform sampler2D stone_tex : source_color, filter_linear_mipmap, repeat_enable;      // Mauerwerk
uniform sampler2D roof_tex : source_color, filter_linear_mipmap, repeat_enable;       // Schindeln
uniform float grain_size = 1.4;
uniform float stone_size = 2.6;
uniform float roof_size = 1.5;
uniform float grain_amount : hint_range(0.0, 1.0) = 0.55;
uniform float grain_level = 0.24;                    // mittlere Helligkeit der Muster: darum schwanken sie
uniform float stone_level = 0.42;
uniform float roof_level = 0.30;
uniform vec4 tint : source_color = vec4(1.0);
uniform float metal_shine : hint_range(0.0, 1.0) = 0.6;
uniform float metal_glow : hint_range(0.0, 1.0) = 0.22;
uniform float near_fade = 0.0;                       // > 0: löst sich auf, wenn die Kamera näher kommt als so viele Meter (Wolken)

varying vec3 lpos;
varying vec3 lnorm;

void vertex() {
	lpos = VERTEX;                                   // im Raum des Netzes: das Muster dreht sich mit dem Zahnrad
	lnorm = NORMAL;
}

vec3 three_sides(sampler2D tex, float size, vec3 w) {
	return texture(tex, lpos.zy / size).rgb * w.x + texture(tex, lpos.xz / size).rgb * w.y + texture(tex, lpos.xy / size).rgb * w.z;
}

void fragment() {
	if (near_fade > 0.0) {                            // Punktraster statt Durchsicht: bleibt im günstigen Durchgang
		float keep = smoothstep(near_fade * 0.3, near_fade, length(VERTEX));
		if (keep < fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))))) {
			discard;
		}
	}
	vec3 w = pow(abs(lnorm), vec3(4.0));
	w /= (w.x + w.y + w.z);
	float kind = COLOR.a;
	float metal = step(0.87, kind);
	float pattern = 1.0;
	if (kind < 0.12) {
		pattern = dot(three_sides(grain_tex, grain_size, w), vec3(0.299, 0.587, 0.114)) / grain_level;
	} else if (kind < 0.37) {
		pattern = dot(three_sides(stone_tex, stone_size, w), vec3(0.299, 0.587, 0.114)) / stone_level;
	} else if (kind > 0.62 && kind < 0.87) {         // Dach: Reihen laufen waagerecht, also nur von den Seiten aufgelegt
		vec2 side = vec2(w.x, w.z + w.y) / (w.x + w.y + w.z);
		vec3 r = texture(roof_tex, lpos.zy / roof_size).rgb * side.x + texture(roof_tex, lpos.xy / roof_size).rgb * side.y;
		pattern = dot(r, vec3(0.299, 0.587, 0.114)) / roof_level;
	}
	vec3 col = COLOR.rgb * tint.rgb * mix(1.0, clamp(pattern, 0.45, 1.5), grain_amount);
	ALBEDO = col;
	METALLIC = metal * metal_shine;
	ROUGHNESS = mix(0.9, 0.32, metal);
	SPECULAR = 0.4;
	EMISSION = col * metal_glow * metal + max(col - vec3(1.0), vec3(0.0));      // überhelle Farbe (Laternenglas) leuchtet
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
	EMISSION += toon_rim(NORMAL, VIEW) * col;
}
