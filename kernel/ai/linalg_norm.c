#include <stddef.h>
#include <stdint.h>

#ifdef __riscv
#include <riscv_vector.h>
#endif

double linalg_norm_f64(const double *vec, size_t n)
{
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        double v = vec[i];
        sum += v * v;
    }
    return __builtin_sqrt(sum);
}

float linalg_norm_f32(const float *vec, size_t n)
{
    float sum = 0.0f;
    for (size_t i = 0; i < n; i++) {
        float v = vec[i];
        sum += v * v;
    }
    return __builtin_sqrtf(sum);
}

#ifdef __riscv
double linalg_norm_f64_rvv(const double *vec, size_t n)
{
    size_t vl;
    vfloat64m1_t vsum = vfmv_v_f_f64m1(0.0, __riscv_vsetvlmax_e64m1());
    for (size_t i = 0; i < n; i += vl) {
        vl = __riscv_vsetvl_e64m1(n - i);
        vfloat64m1_t vvec = __riscv_vle64_v_f64m1(vec + i, vl);
        vsum = __riscv_vfmacc_vv_f64m1(vsum, vvec, vvec, vl);
    }
    double sum = __riscv_vfmv_f_s_f64m1_f64(__riscv_vfredosum_vs_f64m1_f64(vsum, 0.0, vl));
    return __builtin_sqrt(sum);
}
#endif

double linalg_norm_f64_strided(const double *vec, size_t n, size_t stride)
{
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        double v = vec[i * stride];
        sum += v * v;
    }
    return __builtin_sqrt(sum);
}
