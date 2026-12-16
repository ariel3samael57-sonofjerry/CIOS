#include "paper.h"

/* paper-only: no mainnet, no keys */
int obv_filter(int *vol, int *close, size_t n) {
    (void)vol; (void)close; (void)n;
    return 0; /* stub */
}
