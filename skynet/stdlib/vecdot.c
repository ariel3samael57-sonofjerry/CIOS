#include <stddef.h>

/* dimensionally-checked dot product; caller ensures equal length */
double skynet_vec_dot(const double *u, const double *v, size_t dim)
{
    double s = 0.0;
    for (size_t i = 0; i < dim; ++i)
        s += u[i] * v[i];
    return s;
}
