#include <math.h>

typedef struct {
    double re;
    double im;
} Complex;

typedef struct {
    double a, b, c, d;
} Matrix2x2;

typedef struct {
    Complex lambda1;
    Complex lambda2;
} EigenResult;

EigenResult eigen_2x2(const Matrix2x2 *m) {
    double trace = m->a + m->d;
    double det = m->a * m->d - m->b * m->c;
    double disc = trace * trace - 4.0 * det;

    EigenResult res;
    if (disc >= 0.0) {
        double sqrt_disc = sqrt(disc);
        res.lambda1 = (Complex){(trace + sqrt_disc) / 2.0, 0.0};
        res.lambda2 = (Complex){(trace - sqrt_disc) / 2.0, 0.0};
    } else {
        double sqrt_neg_disc = sqrt(-disc);
        res.lambda1 = (Complex){trace / 2.0, sqrt_neg_disc / 2.0};
        res.lambda2 = (Complex){trace / 2.0, -sqrt_neg_disc / 2.0};
    }
    return res;
}
