"													\n\
uniform vec4 CC_SharpTexture;						\n\
attribute vec4 a_position;							\n\
attribute vec2 a_texCoord;							\n\
attribute vec4 a_color;								\n\
#ifdef GL_ES										\n\
varying lowp vec4 v_fragmentColor;					\n\
varying highp vec2 v_texel;							\n\
#else												\n\
varying vec4 v_fragmentColor;						\n\
varying vec2 v_texel;								\n\
#endif												\n\
void main()											\n\
{													\n\
	gl_Position = CC_MVPMatrix * a_position;		\n\
	v_fragmentColor = a_color;						\n\
	v_texel = a_texCoord * CC_SharpTexture.xy;		\n\
}													\n\
";
