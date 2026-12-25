shader_type spatial;
// Pflanzen (Gras, Blumen, Farne, Palmen, Ranken): gemalte Punktfarbe, beidseitig, wiegen sich im Wind. Im vierten Kanal der
// Punktfarbe steht, wie stark der Wind den Punkt bewegt (0 am Fuß .. 1 an der Spitze). Die Normalen zeigen weitgehend nach oben,
// damit ein Büschel als weiche Masse beleuchtet wird und nicht jeder Halm für sich flackert.
render_mode cull_disabled;

#include "res://assets/shaders/toon.gdshaderinc"

uniform vec4 tint : source_color = vec4(1.0, 0.91, 0.82, 1.0);
uniform vec4 sun_tint : source_color = vec4(1.10, 1.06, 0.80, 1.0);     // Farbton zufällig je Pflanze: Richtung Sonnengelb
uniform float wind_strength = 0.10;
uniform float wind_speed = 1.3;
uniform float gust_size = 0.22;
uniform float up_normal : hint_range(0.0, 1.0) = 0.7;
uniform float glow_through : hint_range(0.0, 1.0) = 0.35;               // Durchscheinen im Gegenlicht

varying float hue;

void vertex() {
	hue = INSTANCE_CUSTOM.r;
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float phase = TIME * wind_speed + wp.x * gust_size + wp.z * gust_size * 0.8;
	float sway = (sin(phase) + 0.45 * sin(phase * 2.7 + 1.3)) * wind_strength * COLOR.a;
	vec3 push = (inverse(MODEL_MATRIX) * vec4(sway, -abs(sway) * 0.25, sway * 0.6, 0.0)).xyz;
	VERTEX += push;
	NORMAL = normalize(mix(NORMAL, (inverse(MODEL_MATRIX) * vec4(0.0, 1.0, 0.0, 0.0)).xyz, up_normal));
}

void fragment() {
	vec3 col = COLOR.rgb * tint.rgb * mix(vec3(1.0), sun_tint.rgb, hue);
	ALBEDO = col;
	BACKLIGHT = col * glow_through;
	ROUGHNESS = 0.85;
	SPECULAR = 0.15;
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
	EMISSION += toon_rim(NORMAL, VIEW) * ALBEDO;
}
