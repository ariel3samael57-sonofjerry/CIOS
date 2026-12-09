#include <stdint.h>

double paper_expectancy(double wr, double aw, double lr, double al) {
    return wr * aw - lr * al;
}
