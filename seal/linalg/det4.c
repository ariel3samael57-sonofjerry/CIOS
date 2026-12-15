#include <seal/linalg/det4.h>

double seal_det4(const double m[4][4]) {
    double det = 0.0;
    for (int i = 0; i < 4; ++i) {
        double sign = (i % 2 == 0) ? 1.0 : -1.0;
        double sub[3][3];
        for (int r = 1; r < 4; ++r) {
            int c2 = 0;
            for (int c = 0; c < 4; ++c) {
                if (c == i) continue;
                sub[r-1][c2++] = m[r][c];
            }
        }
        det += sign * m[0][i] * seal_det3(sub);
    }
    return det;
}
