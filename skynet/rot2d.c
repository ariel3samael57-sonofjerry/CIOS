void cios_rot2d(double theta, double m[2][2]) {
    double c = __builtin_cos(theta);
    double s = __builtin_sin(theta);
    m[0][0] = c;  m[0][1] = -s;
    m[1][0] = s;  m[1][1] = c;
}
