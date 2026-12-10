#include <seal/types.h>

/* 2x2 inversion; returns 0 on success, -1 on singular */
int seal_mat2_inv(f64 *dst, const f64 *src)
{
	f64 det = src[0]*src[3] - src[1]*src[2];
	if (det == 0.0) return -1;
	f64 id = 1.0 / det;
	dst[0] =  src[3] * id;
	dst[1] = -src[1] * id;
	dst[2] = -src[2] * id;
	dst[3] =  src[0] * id;
	return 0;
}
