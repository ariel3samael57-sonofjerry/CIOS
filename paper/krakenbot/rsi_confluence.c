#include "cios_kernel.h"

int multi_tf_rsi_confluence(int rsi_1m, int rsi_5m, int rsi_15m) {
    int score = 0;
    if (rsi_1m > 50 && rsi_5m > 50 && rsi_15m > 50) score += 3;
    else if (rsi_1m < 50 && rsi_5m < 50 && rsi_15m < 50) score -= 3;
    if ((rsi_1m > 70 && rsi_5m > 70) || (rsi_1m < 30 && rsi_5m < 30)) score += 2;
    return score;
}
