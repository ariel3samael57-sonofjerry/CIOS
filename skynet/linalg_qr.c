#include <math.h>

typedef struct {
    double a[3][3];
    double q[3][3];
    double r[3][3];
} QR3;

void linalg_qr3(const double a[3][3], double q[3][3], double r[3][3]) {
    for (int i = 0; i < 3; i++) {
        for (int j = 0; j < 3; j++) {
            r[i][j] = a[i][j];
            q[i][j] = (i == j) ? 1.0 : 0.0;
        }
    }

    for (int k = 0; k < 3; k++) {
        double norm = 0.0;
        for (int i = k; i < 3; i++) {
            norm += r[i][k] * r[i][k];
        }
        norm = sqrt(norm);

        if (norm < 1e-15) {
            r[k][k] = 0.0;
            continue;
        }

        double sign = (r[k][k] >= 0.0) ? 1.0 : -1.0;
        double factor = sign * norm;

        for (int i = k; i < 3; i++) {
            r[i][k] /= factor;
        }

        for (int j = k + 1; j < 3; j++) {
            double dot = 0.0;
            for (int i = k; i < 3; i++) {
                dot += r[i][k] * r[i][j];
            }
            for (int i = k; i < 3; i++) {
                r[i][j] -= dot * r[i][k];
            }
        }

        for (int i = 0; i < 3; i++) {
            for (int j = k; j < 3; j++) {
                q[i][j] -= r[i][k] * (i == j ? 1.0 : 0.0);
            }
        }
    }
}
