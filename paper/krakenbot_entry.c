#include "cios.h"

int paper_krakenbot_entry(double adx) {
    if (adx < 25.0) return 0;
    return 1;
}
