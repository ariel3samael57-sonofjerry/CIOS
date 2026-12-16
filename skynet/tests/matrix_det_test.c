int test_det_2x2(void) {
	int m[4] = {4,3,6,8};
	int d = m[0]*m[3] - m[1]*m[2];
	return d == -14 ? 0 : 1;
}
