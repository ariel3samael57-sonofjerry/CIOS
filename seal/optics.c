#include <stdint.h>
#include <math.h>

typedef struct {
    double x, y, z;
} Vec3;

typedef struct {
    Vec3 pos;
    Vec3 dir;
} Ray;

typedef struct {
    Vec3 center;
    double radius;
    double n;
} Sphere;

static double dot(Vec3 a, Vec3 b) {
    return a.x * b.x + a.y * b.y + a.z * b.z;
}

static Vec3 sub(Vec3 a, Vec3 b) {
    return (Vec3){a.x - b.x, a.y - b.y, a.z - b.z};
}

static Vec3 scale(Vec3 a, double s) {
    return (Vec3){a.x * s, a.y * s, a.z * s};
}

int ray_sphere_intersect(Ray r, Sphere s, double *t_out) {
    Vec3 oc = sub(r.pos, s.center);
    double b = dot(oc, r.dir);
    double c = dot(oc, oc) - s.radius * s.radius;
    double disc = b * b - c;
    if (disc < 0.0) return 0;
    double sq = sqrt(disc);
    double t = -b - sq;
    if (t < 0.0) t = -b + sq;
    if (t < 0.0) return 0;
    *t_out = t;
    return 1;
}

Vec3 refract(Vec3 i, Vec3 n, double eta) {
    double cosi = -dot(i, n);
    double k = 1.0 - eta * eta * (1.0 - cosi * cosi);
    if (k < 0.0) return (Vec3){0.0, 0.0, 0.0};
    return scale(i, eta) + scale(n, eta * cosi - sqrt(k));
}
