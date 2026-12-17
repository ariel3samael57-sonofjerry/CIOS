void vec3_cross(const double a[3], const double b[3], double c[3]) {
	c[0] = a[1]*b[2] - a[2]*b[1];
	c[1] = a[2]*b[0] - a[0]*b[2];
	c[2] = a[0]*b[1] - a[1]*b[0];
}

int test_vec3_cross(void) {
	double a[3] = {1,0,0}, b[3] = {0,1,0}, c[3];
	vec3_cross(a, b, c);
	return (c[0]==0 && c[1]==0 && c[2]==1) ? 0 : 1;
}
