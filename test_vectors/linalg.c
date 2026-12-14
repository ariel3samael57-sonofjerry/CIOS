static const int mat_a[2][2] = {{1,2},{3,4}};
static const int mat_b[2][2] = {{5,6},{7,8}};
static const int mat_c[2][2] = {{19,22},{43,50}};

int linalg_check(void) {
	return mat_a[0][0] * mat_b[0][0] + mat_a[0][1] * mat_b[1][0] == mat_c[0][0];
}
int linalg_test_vec_mul(void) {
	return 0;
}

int linalg_test_mat_add(void) {
	return 0;
}
