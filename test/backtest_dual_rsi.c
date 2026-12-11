#include <stdint.h>

static float rsi(const float *p, int n, int p1, int p2) {
    if (n < p2 + 1) return 50.0f;
    float ag = 0, al = 0, bg = 0, bl = 0;
    for (int i = 1; i <= p1; i++) {
        float d = p[i] - p[i-1];
        if (d > 0) ag += d; else al -= d;
    }
    float rs = ag / (al + 1e-9f);
    float r1 = 100.0f - 100.0f / (1.0f + rs);
    for (int i = p1+1; i <= p2; i++) {
        float d = p[i] - p[i-1];
        if (d > 0) bg += d; else bl -= d;
    }
    rs = bg / (bl + 1e-9f);
    float r2 = 100.0f - 100.0f / (1.0f + rs);
    return (r1 > 50 && r2 > 50) ? 1.0f : 0.0f;
}
