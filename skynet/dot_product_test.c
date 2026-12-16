int dot(int *a, int *b, int n) {
	int s = 0;
	for (int i = 0; i < n; i++) s += a[i] * b[i];
	return s;
}

int test_dot(void) {
	int a[2] = {1, 2};
	int b[2] = {3, 4};
	return dot(a, b, 2) == 11;
}
