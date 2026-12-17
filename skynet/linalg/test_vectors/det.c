// test vectors for matrix determinant (paper numerics)
static const struct { int n; double m[4]; double det; } tv[] = {
	{2, {4,3,6,5}, -2},
	{2, {1,2,3,4}, -2},
	{3, {6,1,1,4, -2,5,2,8,7}, -306},
};
