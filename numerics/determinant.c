/* numerics: basic 2x2 det */
double det2(double a, double b, double c, double d) {
    return a*d - b*c;
}

int det_test(void) {
    return det2(1,2,3,4) == -2 ? 0 : 1;
}
