shader_type spatial;
// Dunkle Kontur um ein Sammelobjekt: dieselbe Form etwas größer, nur die Rückseiten gezeichnet.
render_mode unshaded, cull_front;

uniform vec4 line : source_color = vec4(0.30, 0.11, 0.02, 1.0);
uniform float grow : hint_range(0.0, 0.5) = 0.13;

void vertex() {
	VERTEX *= 1.0 + grow;
}

void fragment() {
	ALBEDO = line.rgb;
}
