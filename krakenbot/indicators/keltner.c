#include <math.h>
double keltner_upper(double ema, double atr, double mult) { return ema + atr * mult; }
double keltner_lower(double ema, double atr, double mult) { return ema - atr * mult; }
double keltner_mid(double ema) { return ema; }
