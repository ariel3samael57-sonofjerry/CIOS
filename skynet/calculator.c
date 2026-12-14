#include <stdint.h>

double calc_voltage(double current, double resistance) {
    return current * resistance;
}

double calc_power(double voltage, double current) {
    return voltage * current;
}
