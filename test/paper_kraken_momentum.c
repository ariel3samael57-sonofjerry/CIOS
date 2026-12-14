#include <stddef.h>
#include <stdint.h>

int paper_kraken_momentum(uint64_t *p, size_t n, size_t w) {
    if (!p || n < w || w < 2) return 0;
    int64_t sum = 0;
    for (size_t i = 0; i < w; i++) sum += (int64_t)p[i];
    int64_t prev = sum / (int64_t)w;
    for (size_t i = w; i < n; i++) {
        sum += (int64_t)p[i] - (int64_t)p[i - w];
        int64_t cur = sum / (int64_t)w;
        if (cur <= prev) return 0;
        prev = cur;
    }
    return 1;
}
#include <stdint.h>

static int32_t ema(int32_t price, int32_t prev, int32_t alpha) {
	return (alpha * price + (1000 - alpha) * prev) / 1000;
}

int paper_kraken_momentum(void) {
	int32_t closes[8] = {100,101,103,102,105,107,106,110};
	int32_t fast = closes[0], slow = closes[0];
	int pass = 0;
	for (int i = 1; i < 8; i++) {
		fast = ema(closes[i], fast, 200);
		slow = ema(closes[i], slow, 50);
		if (fast > slow) pass++;
	}
	return pass > 3 ? 0 : 1;
}
