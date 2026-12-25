shader_type sky;
// Gemalter Himmel: Verlauf vom tiefen Blau oben zum hellen Dunst am Horizont, Sonnenschein und ein Band gemalter Haufenwolken.
// Die Wolken kommen als Rundbild (tools/blender/umwelt/himmel.py): quer einmal um den Horizont, hoch von low_deg bis high_deg.

uniform vec4 top_color : source_color = vec4(0.16, 0.44, 0.93, 1.0);
uniform vec4 mid_color : source_color = vec4(0.35, 0.63, 0.95, 1.0);
uniform vec4 horizon_color : source_color = vec4(0.76, 0.91, 0.98, 1.0);
uniform vec4 ground_color : source_color = vec4(0.30, 0.62, 0.80, 1.0);
uniform sampler2D clouds : source_color, filter_linear_mipmap, repeat_enable;
uniform float low_deg = -3.0;
uniform float high_deg = 42.0;
uniform float turn = 0.0;                            // Wolkenband um die Hochachse drehen (0..1)
uniform float drift = 0.0006;                        // langsames Wandern
uniform float sun_glow : hint_range(0.0, 2.0) = 0.5;

void sky() {
	vec3 dir = normalize(EYEDIR);
	float up = dir.y;
	vec3 col = mix(horizon_color.rgb, mid_color.rgb, smoothstep(0.0, 0.28, up));
	col = mix(col, top_color.rgb, smoothstep(0.2, 0.85, up));
	col = mix(col, ground_color.rgb, smoothstep(0.0, -0.12, up));
	float to_sun = max(dot(dir, LIGHT0_DIRECTION), 0.0);
	col += LIGHT0_COLOR * (pow(to_sun, 220.0) * 1.5 + pow(to_sun, 9.0) * 0.16) * sun_glow;
	float elev = degrees(asin(clamp(up, -1.0, 1.0)));
	float v = 1.0 - (elev - low_deg) / (high_deg - low_deg);
	if (v > 0.0 && v < 1.0) {
		vec4 c = texture(clouds, vec2(atan(dir.x, dir.z) / TAU + 0.5 + turn + TIME * drift, v));
		col = mix(col, c.rgb, c.a);
	}
	COLOR = col;
}
