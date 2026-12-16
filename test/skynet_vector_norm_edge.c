#include <assert.h>
#include <math.h>

static double skynet_vec_norm(const double *v, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += v[i]*v[i];
    return sqrt(s);
}

int main(void) {
    double z[] = {0.0, 0.0};
    assert(skynet_vec_norm(z, 2) == 0.0);
    double e[] = {3.0, 4.0};
    assert(skynet_vec_norm(e, 2) == 5.0);
    return 0;
}
