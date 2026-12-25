#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint64_t price;
    uint64_t size;
} cios_level_t;

typedef struct {
    cios_level_t bids[16];
    cios_level_t asks[16];
    uint8_t bid_depth;
    uint8_t ask_depth;
    uint64_t mid_price;
    uint64_t spread;
} cios_book_t;

static uint64_t cios_xorshift64(uint64_t *state) {
    uint64_t x = *state;
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    *state = x;
    return x;
}

static uint64_t cios_rand_range(uint64_t *state, uint64_t min, uint64_t max) {
    if (max <= min) return min;
    uint64_t r = cios_xorshift64(state);
    return min + (r % (max - min + 1));
}

void cios_synth_book_init(cios_book_t *book, uint64_t seed, uint64_t base_price, uint64_t tick_size) {
    if (!book || base_price == 0 || tick_size == 0) return;

    uint64_t state = seed ? seed : 0x123456789abcdefULL;
    book->mid_price = base_price;
    book->bid_depth = 0;
    book->ask_depth = 0;

    uint64_t max_spread_ticks = cios_rand_range(&state, 1, 10);
    uint64_t half_spread = (max_spread_ticks * tick_size) / 2;
    if (half_spread == 0) half_spread = tick_size;

    uint64_t bid_price = base_price;
    if (bid_price > half_spread) {
        bid_price -= half_spread;
    } else {
        bid_price = 0;
    }

    uint64_t ask_price = base_price;
    ask_price += half_spread;

    uint64_t base_size = cios_rand_range(&state, 100, 1000);

    for (uint8_t i = 0; i < 16; i++) {
        uint64_t size = base_size + cios_rand_range(&state, 0, 500);
        uint64_t price_offset = (uint64_t)i * tick_size;

        if (bid_price > price_offset) {
            book->bids[i].price = bid_price - price_offset;
            book->bids[i].size = size;
            book->bid_depth++;
        } else {
            book->bids[i].price = 0;
            book->bids[i].size = 0;
        }

        book->asks[i].price = ask_price + price_offset;
        book->asks[i].size = size;
        book->ask_depth++;
    }

    book->spread = ask_price - bid_price;
}

void cios_synth_book_tick(cios_book_t *book, uint64_t seed) {
    if (!book || book->bid_depth == 0 || book->ask_depth == 0) return;

    uint64_t state = seed ? seed : 0x123456789abcdefULL;
    uint64_t tick_size = book->spread > 0 ? book->spread / 2 : 1;
    if (tick_size == 0) tick_size = 1;

    int64_t price_shift = (int64_t)cios_rand_range(&state, 0, 5) - 2;
    if (price_shift != 0) {
        int64_t shift_amount = price_shift * tick_size;
        
        for (uint8_t i = 0; i < book->bid_depth; i++) {
            int64_t new_price = (int64_t)book->bids[i].price + shift_amount;
            if (new_price > 0) {
                book->bids[i].price = (uint64_t)new_price;
            } else {
                book->bids[i].price = 0;
                book->bids[i].size = 0;
            }
        }

        for (uint8_t i = 0; i < book->ask_depth; i++) {
            int64_t new_price = (int64_t)book->asks[i].price + shift_amount;
            if (new_price > 0) {
                book->asks[i].price = (uint64_t)new_price;
            } else {
                book->asks[i].price = 0;
                book->asks[i].size = 0;
            }
        }

        uint64_t new_bid = book->bids[0].price;
        uint64_t new_ask = book->asks[0].price;
        if (new_bid > 0 && new_ask > 0 && new_bid < new_ask) {
            book->mid_price = (new_bid + new_ask) / 2;
            book->spread = new_ask - new_bid;
        }
    }

    for (uint8_t i = 0; i < book->bid_depth; i++) {
        if (book->bids[i].size > 0) {
            uint64_t delta = cios_rand_range(&state, 0, 100);
            if (delta > 0) {
                if (book->bids[i].size > delta) {
                    book->bids[i].size -= delta;
                } else {
                    book->bids[i].size = 0;
                }
            } else {
                book->bids[i].size += delta;
            }
        }
    }

    for (uint8_t i = 0; i < book->ask_depth; i++) {
        if (book->asks[i].size > 0) {
            uint64_t delta = cios_rand_range(&state, 0, 100);
            if (delta > 0) {
                if (book->asks[i].size > delta) {
                    book->asks[i].size -= delta;
                } else {
                    book->asks[i].size = 0;
                }
            } else {
                book->asks[i].size += delta;
            }
        }
    }
}
