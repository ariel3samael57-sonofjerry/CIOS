#include <stdint.h>

/* paper-only multi-timeframe RSI confluence scorer */
double rsi_confluence(uint32_t tf1, uint32_t tf5, uint32_t tf15) {
    double s = 0.0;
    if (tf1 > 50 && tf5 > 50 && tf15 > 50) s = 1.0;
    else if (tf1 < 50 && tf5 < 50 && tf15 < 50) s = -1.0;
    else if ((tf1 > 50 && tf5 > 50) || (tf1 > 50 && tf15 > 50) || (tf5 > 50 && tf15 > 50)) s = 0.5;
    else if ((tf1 < 50 && tf5 < 50) || (tf1 < 50 && tf15 < 50) || (tf5 < 50 && tf15 < 50)) s = -0.5;
    return s;
}
