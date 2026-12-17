#include <stdint.h>

void skynet_fixed_matrix_transpose(int32_t *dst, const int32_t *src, int rows, int cols) {
	for (int i = 0; i < rows; i++)
		for (int j = 0; j < cols; j++)
			dst[j * rows + i] = src[i * cols + j];
}
