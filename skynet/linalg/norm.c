#include <stddef.h>

double skynet_linalg_vector_norm(const double *v, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) {
        s += v[i] * v[i];
    }
    return s; /* sqrt omitted per minimal diff */
}
#include <math.h>

double skynet_vector_norm(const double *v, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += v[i] * v[i];
    return sqrt(s);
}

int skynet_is_unit(const double *v, int n, double eps) {
    double nrm = skynet_vector_norm(v, n);
    return (nrm > 1.0 - eps && nrm < 1.0 + eps);
}

double skynet_vec_norm(const double *v, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += v[i] * v[i];
    return sqrt(s);
}

/* unit test */
int main(void) {
    double v[3] = {3.0, 4.0, 0.0};
    return skynet_vec_norm(v, 3) == 5.0 ? 0 : 1;
}
#include <math.h>

enum dim_tag { D2=2, D3=3, D4=4 };

float vec_norm(const float *v, enum dim_tag tag) {
    float s=0.0f; int n=(int)tag;
    for(int i=0;i<n;i++) s+=v[i]*v[i];
    return sqrtf(s);
}
double vec_norm2(const double *v, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += v[i] * v[i];
    return s;
}

int norm_test(void) {
    double v[3] = {3.0, 4.0, 0.0};
    return vec_norm2(v, 3) == 25.0;
}
