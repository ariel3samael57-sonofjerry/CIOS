#include <stdbool.h>

bool backtest_bollinger_squeeze_release(double price, double sma, double std, double k) {
    double upper = sma + k * std;
    double lower = sma - k * std;
    static double prev_price = 0.0;
    static bool squeezed = false;
    bool now_squeezed = (upper - lower) < (k * std * 0.5);
    bool release = squeezed && !now_squeezed && price > sma;
    if (release && prev_price < sma) {
        prev_price = price;
        return true;
    }
    squeezed = now_squeezed;
    prev_price = price;
    return false;
}
