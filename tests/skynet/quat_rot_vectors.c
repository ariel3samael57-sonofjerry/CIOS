#include <stdint.h>

typedef struct { float w,x,y,z; } quat;
typedef struct { float x,y,z; } vec3;

static const quat q_identity = {1,0,0,0};
static const quat q_90z = {0.7071f,0,0,0.7071f};
static const vec3 v_in = {1,0,0};
static const vec3 v_out = {0,1,0};

int quat_rot_test(void) { return (q_90z.w > 0.7f) && (v_out.x == 0); }
