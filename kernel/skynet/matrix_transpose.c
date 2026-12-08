/* Freestanding Skynet matrix transpose primitive */

typedef unsigned long size_t;

/**
 * skynet_matrix_transpose_f32 - Transpose a rows x cols matrix into out.
 * @src: Pointer to row-major input matrix of size rows * cols.
 * @out: Pointer to row-major destination matrix of size cols * rows.
 * @rows: Number of rows in src.
 * @cols: Number of columns in src.
 *
 * Returns 0 on success, or -1 on invalid arguments.
 */
int skynet_matrix_transpose_f32(const float *src, float *out, size_t rows, size_t cols)
{
	size_t r, c;

	if (!src || !out || rows == 0 || cols == 0)
		return -1;

	for (r = 0; r < rows; ++r) {
		for (c = 0; c < cols; ++c) {
			out[c * rows + r] = src[r * cols + c];
		}
	}

	return 0;
}
