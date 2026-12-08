static const struct matmul_vec {
	int m, n, k;
	int a[4], b[4], c[4];
} matmul_vectors[] = {
	{2, 2, 2, {1, 2, 3, 4}, {5, 6, 7, 8}, {19, 22, 43, 50}},
	{1, 1, 1, {7}, {3}, {21}},
};
