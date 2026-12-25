shader_type spatial;
// Küstenwasser: am Ufer klar und hell türkis, nach außen tiefblau; Schaumsäume laufen aufs Ufer zu. Tiefe und Ufernähe kommen aus
// der Punktfarbe des Wassernetzes (R = Tiefe 0..1 über 3 m, G = Ufernähe 1..0 über 2,4 m) – das läuft in jedem Renderer gleich.
render_mode blend_mix, depth_draw_never, cull_back;

uniform vec4 shallow_color : source_color = vec4(0.30, 0.88, 0.80, 1.0);
uniform vec4 mid_color : source_color = vec4(0.06, 0.62, 0.72, 1.0);
uniform vec4 deep_color : source_color = vec4(0.07, 0.33, 0.58, 1.0);
uniform vec4 foam_color : source_color = vec4(1.0, 1.0, 0.98, 1.0);
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D foam_tex : filter_linear_mipmap, repeat_enable;
uniform float shore_alpha : hint_range(0.0, 1.0) = 0.42;
uniform float deep_alpha : hint_range(0.0, 1.0) = 0.93;
uniform float wave_speed = 0.6;
uniform float wave_depth : hint_range(0.0, 2.0) = 0.5;
uniform float foam_bands = 1.7;                      // Schaumsäume je Uferbreite
uniform float sparkle : hint_range(0.0, 2.0) = 0.6;

varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float depth = COLOR.r;
	float shore = COLOR.g;
	vec2 uv = wpos.xz;
	vec3 n1 = texture(normal_tex, uv * 0.11 + vec2(TIME * 0.021, TIME * 0.013) * wave_speed).rgb;
	vec3 n2 = texture(normal_tex, uv * 0.19 - vec2(TIME * 0.017, -TIME * 0.024) * wave_speed).rgb;
	vec3 t = n1 + n2 - 1.0;                              // Wellen in der Welt verrechnet: das Netz hat keine Tangenten
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(t.x * wave_depth, 1.0, t.y * wave_depth)), 0.0)).xyz);
	vec3 col = mix(shallow_color.rgb, mid_color.rgb, smoothstep(0.0, 0.30, depth));
	col = mix(col, deep_color.rgb, smoothstep(0.25, 0.85, depth));
	// Schaum: ein fester Saum direkt am Ufer und wandernde Säume davor, vom Fleckenmuster aufgerissen
	float pattern = texture(foam_tex, uv * 0.16 + vec2(TIME * 0.02, 0.0)).r * 0.6 + texture(foam_tex, uv * 0.37 - vec2(0.0, TIME * 0.03)).r * 0.4;
	float ragged = shore + (pattern - 0.45) * 0.22;      // das Muster reißt die Säume auf: keine sauberen Höhenlinien
	float run = fract(ragged * foam_bands + TIME * 0.16 * wave_speed);
	float band = smoothstep(0.55, 0.9, run) * smoothstep(1.0, 0.9, run) * smoothstep(0.30, 0.62, shore);
	float edge = smoothstep(0.84, 0.99, ragged);
	float foam = clamp(max(edge, band * smoothstep(0.30, 0.65, pattern + shore * 0.35)) + smoothstep(0.74, 0.95, pattern) * smoothstep(0.62, 0.95, shore) * 0.35, 0.0, 1.0);
	// Lichtnetz auf der Oberfläche in den flachen Zonen
	float glint = smoothstep(0.55, 0.9, pattern) * (1.0 - depth) * sparkle * 0.25;
	ALBEDO = mix(col + glint, foam_color.rgb, foam);
	float deep = mix(deep_alpha, 1.0, smoothstep(0.85, 1.0, depth));      // ganz draußen deckt das Wasser: dort liegt kein Meeresboden mehr
	ALPHA = mix(mix(shore_alpha, deep, smoothstep(0.0, 0.40, depth)), 1.0, foam);
	ROUGHNESS = mix(0.30, 0.7, foam);
	SPECULAR = 0.25;
	EMISSION = ALBEDO * 0.10;
}
