#include <stdbool.h>

bool keltner_breakout(double price, double upper, double lower) {
    return price > upper || price < lower;
}
