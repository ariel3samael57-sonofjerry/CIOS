#include <stdint.h>

typedef struct {
    int64_t entry_price;
    int64_t max_adverse;
} position_t;

static inline void position_init(position_t *p, int64_t entry) {
    p->entry_price = entry;
    p->max_adverse = 0;
}

static inline void position_update_mae(position_t *p, int64_t current) {
    int64_t adverse = p->entry_price - current;
    if (adverse > p->max_adverse) p->max_adverse = adverse;
}
