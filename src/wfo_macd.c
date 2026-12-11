#include "cios.h"

int wfo_macd_paper(const int *closes, int n, int *best_fast, int *best_slow) {
    int best = -1;
    for (int f = 8; f <= 12; f++) {
        for (int s = 21; s <= 29; s++) {
            if (s <= f) continue;
            int score = 0;
            for (int i = s; i < n; i++) {
                if (closes[i] > closes[i-1]) score++;
            }
            if (score > best) {
                best = score;
                *best_fast = f;
                *best_slow = s;
            }
        }
    }
    return best >= 0;
}
