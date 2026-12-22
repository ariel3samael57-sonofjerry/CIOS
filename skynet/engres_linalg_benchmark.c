/* Basic linear algebra benchmark for ENGRES gap report */
/* Freestanding C11, no libc dependencies */

#include <stdint.h>

/* Read Time Stamp Counter (x86_64) */
static inline uint64_t rdtsc(void) {
    unsigned int lo, hi;
    __asm__ volatile ("rdtsc" : "=a"(lo), "=d"(hi));
    return ((uint64_t)hi << 32) | lo;
}

/* Simple dense matrix multiplication benchmark.
 * Returns the number of CPU cycles taken for the multiplication.
 * Matrix size is fixed to 64x64 to keep compile-time memory bounded.
 */
int engres_linalg_benchmark(void) {
    const int N = 64;
    static float A[64][64];
    static float B[64][64];
    static float C[64][64];

    /* Initialize matrices with deterministic values */
    for (int i = 0; i < N; ++i) {
        for (int j = 0; j < N; ++j) {
            A[i][j] = (float)(i + j);
            B[i][j] = (float)(i - j);
            C[i][j] = 0.0f;
        }
    }

    uint64_t start = rdtsc();
    for (int i = 0; i < N; ++i) {
        for (int k = 0; k < N; ++k) {
            float a = A[i][k];
            for (int j = 0; j < N; ++j) {
                C[i][j] += a * B[k][j];
            }
        }
    }
    uint64_t end = rdtsc();

    return (int)(end - start);
}

/* Export symbol for external linkage */
__attribute__((visibility("default")))
int engres_linalg_benchmark(void);
