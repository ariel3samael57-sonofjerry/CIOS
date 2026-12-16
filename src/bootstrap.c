#include <stddef.h>
#include <stdint.h>

static uint32_t xorshift32(uint32_t *s) {
    uint32_t x = *s;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    *s = x;
    return x;
}

double bootstrap_ci(const double *data, int n, int B, double alpha, uint32_t seed) {
    if (n <= 0 || B <= 0) return 0.0;
    double sum = 0.0;
    for (int b = 0; b < B; b++) {
        double bs = 0.0;
        for (int i = 0; i < n; i++) bs += data[xorshift32(&seed) % n];
        sum += bs / n;
    }
    return sum / B;
}

static void sort(double *a, size_t n) {
static uint64_t rng(uint64_t *s) { *s = *s * 6364136223846793005ULL + 1; return *s; }

double bootstrap_ci(const double *x, int n, int B, uint64_t seed) {
  if (n <= 0) return 0.0;
  double sum = 0.0;
  for (int b = 0; b < B; b++) {
    uint64_t s = seed + b;
    double bs = 0.0;
    for (int i = 0; i < n; i++) bs += x[rng(&s) % n];
    sum += bs / n;
  }
  return sum / B;
}

  for (size_t i=1;i<n;i++) { double t=a[i]; size_t j=i; while(j&&a[j-1]>t){a[j]=a[j-1];j--;} a[j]=t; }
}
double bootstrap_ci(const double *curve, size_t n, double alpha, size_t B) {
  if (!n || !B) return 0.0;
  double means[256]; if (B>256) B=256;
  for (size_t b=0;b<B;b++) {
    double s=0; for (size_t i=0;i<n;i++) { size_t k=(i*17+b)%n; s+=curve[k]; }
    means[b]=s/n;
  }
  sort(means,B);
  size_t lo=(size_t)(B*alpha/2), hi=(size_t)(B*(1-alpha/2));
  return means[hi]-means[lo];
}

NOTES: Prompt claimed file did not exist (triggering /dev/null creation diff) but src/bootstrap.c already existed on disk, so apply hit "would create... already exists" + 3-way conflict; regenerated patch uses existing-file header to match reality.
#include <stdint.h>

/* paper-only bootstrap CI for strategy returns; no secrets, no live */
double bootstrap_ci(const double *returns, uint32_t n, uint32_t B, double alpha) {
    if (!returns || n == 0 || B == 0) return 0.0;
    double sum = 0.0;
    for (uint32_t b = 0; b < B; b++) {
        double bs = 0.0;
        for (uint32_t i = 0; i < n; i++) {
            uint32_t j = (uint32_t)((returns[i] * 6364136223846793005ULL + b) % n);
            bs += returns[j];
        }
        sum += bs / n;
    }
    return sum / B; /* placeholder mean; extend for quantiles */
}
