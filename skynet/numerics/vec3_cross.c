typedef struct { double x, y, z; } vec3;

vec3 vec3_cross(vec3 a, vec3 b) {
    vec3 r = {
        a.y * b.z - a.z * b.y,
        a.z * b.x - a.x * b.z,
        a.x * b.y - a.y * b.x
    };
    return r;
}
