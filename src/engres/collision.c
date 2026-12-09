#include <stdbool.h>

bool cios_engres_collide2d(float x1, float y1, float r1,
                           float x2, float y2, float r2) {
    float dx = x1 - x2;
    float dy = y1 - y2;
    float dist2 = dx*dx + dy*dy;
    float rad = r1 + r2;
    return dist2 <= rad*rad;
}

/* unit check stub: cios_engres_collide2d(0,0,1, 3,0,1) == false */
