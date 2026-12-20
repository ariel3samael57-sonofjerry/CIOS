/* CIOS SEAL: 4x4 fixed-point matrix operations (16.16 format) */
#ifndef CIOS_SEAL_LINALG_H
#define CIOS_SEAL_LINALG_H

typedef int int32_t;
typedef long long int64_t;

#define SEAL_FP_SHIFT 16
#define SEAL_MAT4_SIZE 16

typedef struct {
	int32_t m[16];
} seal_mat4_t;

static inline void seal_mat4_identity(seal_mat4_t *dst)
{
	for (int i = 0; i < SEAL_MAT4_SIZE; ++i) {
		dst->m[i] = 0;
	}
	dst->m[0] = 1 << SEAL_FP_SHIFT;
	dst->m[5] = 1 << SEAL_FP_SHIFT;
	dst->m[10] = 1 << SEAL_FP_SHIFT;
	dst->m[15] = 1 << SEAL_FP_SHIFT;
}

static inline void seal_mat4_mul(seal_mat4_t *dst, const seal_mat4_t *a, const seal_mat4_t *b)
{
	seal_mat4_t tmp;
	for (int row = 0; row < 4; ++row) {
		for (int col = 0; col < 4; ++col) {
			int64_t sum = 0;
			for (int k = 0; k < 4; ++k) {
				int64_t val_a = (int64_t)a->m[row * 4 + k];
				int64_t val_b = (int64_t)b->m[k * 4 + col];
				sum += (val_a * val_b) >> SEAL_FP_SHIFT;
			}
			tmp.m[row * 4 + col] = (int32_t)sum;
		}
	}
	*dst = tmp;
}

static inline int seal_mat4_equal(const seal_mat4_t *a, const seal_mat4_t *b)
{
	for (int i = 0; i < SEAL_MAT4_SIZE; ++i) {
		if (a->m[i] != b->m[i])
			return 0;
	}
	return 1;
}

#endif /* CIOS_SEAL_LINALG_H */
