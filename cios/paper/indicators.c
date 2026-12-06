#include <stdint.h>

typedef struct {
    double price;
    double highest;
    double lowest;
    double average;
} CCIInput;

double cci_compute(const CCIInput *input) {
    if (input == 0) {
        return 0.0;
    }

    double typical_price = (input->price + input->highest + input->lowest) / 3.0;
    double mean_deviation = 0.0;

    if (input->average != 0.0) {
        mean_deviation = (typical_price - input->average) / input->average;
    }

    double cci = (typical_price - input->average) / (0.015 * mean_deviation);
    return cci;
}
