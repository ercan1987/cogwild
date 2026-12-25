shader_type spatial;
// Requisiten (Boot, Pfosten, Zahnräder, Hütte, ferne Inseln): gemalte Punktfarbe, darüber eine feine Maserung von drei Seiten.
// Vierter Kanal der Punktfarbe: wie metallisch die Stelle ist (0 = Holz, Stoff, Stein .. 1 = Messing).
render_mode cull_disabled;

uniform sampler2D grain_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform float grain_size = 1.4;
uniform float grain_amount : hint_range(0.0, 1.0) = 0.4;
uniform float grain_level = 0.24;                    // mittlere Helligkeit der Maserung: darum schwankt sie
uniform vec4 tint : source_color = vec4(1.0);
uniform float metal_shine : hint_range(0.0, 1.0) = 0.6;
uniform float metal_glow : hint_range(0.0, 1.0) = 0.16;

varying vec3 lpos;
varying vec3 lnorm;

void vertex() {
	lpos = VERTEX;                                   // im Raum des Netzes: die Maserung dreht sich mit dem Zahnrad
	lnorm = NORMAL;
}

void fragment() {
	vec3 w = pow(abs(lnorm), vec3(4.0));
	w /= (w.x + w.y + w.z);
	vec3 g = texture(grain_tex, lpos.zy / grain_size).rgb * w.x + texture(grain_tex, lpos.xz / grain_size).rgb * w.y + texture(grain_tex, lpos.xy / grain_size).rgb * w.z;
	float grain = clamp(dot(g, vec3(0.299, 0.587, 0.114)) / grain_level, 0.55, 1.45);
	float metal = clamp(COLOR.a, 0.0, 1.0);
	vec3 col = COLOR.rgb * tint.rgb * mix(1.0, grain, grain_amount * (1.0 - metal));
	ALBEDO = col;
	METALLIC = metal * metal_shine;
	ROUGHNESS = mix(0.9, 0.32, metal);
	SPECULAR = 0.4;
	EMISSION = col * metal_glow * metal + max(col - vec3(1.0), vec3(0.0));      // überhelle Farbe (Laternenglas) leuchtet
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
}
