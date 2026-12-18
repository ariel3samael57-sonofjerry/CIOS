#include <stdbool.h>

bool walk_forward_validate(const double *prices, int len, double thresh) {
    if (len < 4) return false;
    int wins = 0, tests = 0;
    for (int w = 2; w < len / 2; w += 2) {
        double sum = 0.0;
        for (int i = 0; i < w; i++) sum += prices[i];
        double m = sum / w;
        for (int j = w; j < w + 2 && j < len; j++) {
            tests++;
            if ((prices[j] - m) * (prices[j-1] - m) < 0.0 || (prices[j] - m) * thresh < 0.0) wins++;
        }
    }
    return tests > 0 && (double)wins / tests > 0.5;
}
