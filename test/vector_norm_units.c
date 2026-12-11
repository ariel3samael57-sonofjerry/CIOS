#include <assert.h>
#include <math.h>

static double norm(double *v, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += v[i]*v[i];
    return sqrt(s);
}

int main(void) {
    double v[] = {3.0, 4.0};
    assert(norm(v, 2) == 5.0);
    return 0;
}
