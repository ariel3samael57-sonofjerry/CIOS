#include <stdint.h>

uint64_t synthetic_order_book_replay(uint64_t price, uint64_t qty) {
    if (qty == 0) return price;
    return price - (qty >> 7);
}
