double cios_det4x4(const double m[4][4]) {
    double s0 = m[0][0]*m[1][1] - m[0][1]*m[1][0];
    double s1 = m[0][0]*m[1][2] - m[0][2]*m[1][0];
    double s2 = m[0][0]*m[1][3] - m[0][3]*m[1][0];
    double s3 = m[0][1]*m[1][2] - m[0][2]*m[1][1];
    double s4 = m[0][1]*m[1][3] - m[0][3]*m[1][1];
    double s5 = m[0][2]*m[1][3] - m[0][3]*m[1][2];
    double c5 = m[2][2]*m[3][3] - m[2][3]*m[3][2];
    double c4 = m[2][1]*m[3][3] - m[2][3]*m[3][1];
    double c3 = m[2][1]*m[3][2] - m[2][2]*m[3][1];
    double c2 = m[2][0]*m[3][3] - m[2][3]*m[3][0];
    double c1 = m[2][0]*m[3][2] - m[2][2]*m[3][0];
    double c0 = m[2][0]*m[3][1] - m[2][1]*m[3][0];
    return s0*c5 - s1*c4 + s2*c3 + s3*c2 - s4*c1 + s5*c0;
}
