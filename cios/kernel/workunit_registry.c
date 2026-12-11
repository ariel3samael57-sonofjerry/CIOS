#include <stdint.h>
struct handle { uint64_t fp; uint32_t daily, lease; float rel; };
int bind_fp(struct handle *h, uint64_t fp) { if (h->fp && h->fp != fp) return -1; h->fp = fp; return 0; }
int check_caps(struct handle *h) { return (h->daily < 200 && h->lease < 2) ? 0 : -1; }
void update_rel(struct handle *h, int agree, int n) { if (n >= 20) h->rel = (h->rel * (n-1) + agree) / n; if (h->rel < 0.8f) h->rel = 0; }
int distinct_fp(uint64_t a, uint64_t b) { return a != b; }
