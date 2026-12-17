#include "fitness.h"

int fitness_trade_freq_cap(int trades, int cap) {
    if (trades > cap) {
        return cap;
    }
    return trades;
}
