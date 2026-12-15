void fib_retrace(double hi, double lo, double *lv) {
    double d = hi - lo;
    lv[0] = hi;
    lv[1] = hi - d * 0.236;
    lv[2] = hi - d * 0.382;
    lv[3] = hi - d * 0.5;
    lv[4] = hi - d * 0.618;
    lv[5] = hi - d * 0.786;
    lv[6] = lo;
}
