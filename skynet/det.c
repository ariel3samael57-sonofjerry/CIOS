int det2(int m[2][2]) { return m[0][0]*m[1][1]-m[0][1]*m[1][0]; }

int test_det2(void) {
  int m[2][2]={{4,3},{2,1}};
  return det2(m)==-2;
}
double skynet_det(const double m[2][2]) {
    return m[0][0] * m[1][1] - m[0][1] * m[1][0];
}
double skynet_det2(const double m[2][2]) {
	return m[0][0] * m[1][1] - m[0][1] * m[1][0];
}
