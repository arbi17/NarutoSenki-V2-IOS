// Draws enlarged pixel art with crisp pixels of even width: each texel is flat, and only
// the one screen pixel that straddles two texels is blended.
// CC_SharpTexture = texture width, texture height, screen pixels per texel in x and y.
"													\n\
#ifdef GL_ES										\n\
precision highp float;								\n\
varying lowp vec4 v_fragmentColor;					\n\
varying highp vec2 v_texel;							\n\
#else												\n\
varying vec4 v_fragmentColor;						\n\
varying vec2 v_texel;								\n\
#endif												\n\
uniform vec4 CC_SharpTexture;						\n\
uniform sampler2D CC_Texture0;						\n\
void main()											\n\
{													\n\
	vec2 seam = floor(v_texel + 0.5);				\n\
	vec2 p = seam + clamp((v_texel - seam) * CC_SharpTexture.zw, -0.5, 0.5);	\n\
	gl_FragColor = v_fragmentColor * texture2D(CC_Texture0, p / CC_SharpTexture.xy);	\n\
}													\n\
";
