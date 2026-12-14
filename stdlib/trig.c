#include <math.h>

double sin(double x) { return __builtin_sin(x); }
double cos(double x) { return __builtin_cos(x); }
double tan(double x) { return __builtin_tan(x); }
double atan2(double y, double x) { return __builtin_atan2(y, x); }
