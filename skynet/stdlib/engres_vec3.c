typedef struct { int32_t x, y, z; } vec3f;
vec3f vec3f_cross(vec3f a, vec3f b) {
    vec3f r;
    r.x = a.y*b.z - a.z*b.y;
    r.y = a.z*b.x - a.x*b.z;
    r.z = a.x*b.y - a.y*b.x;
    return r;
}
