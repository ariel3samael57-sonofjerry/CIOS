#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>

typedef struct {
    uint64_t order_id;
    uint64_t symbol_id;
    int64_t  qty_requested;
    int64_t  qty_filled;
    uint64_t price_x1e8;
    bool     is_buy;
} paper_order_t;

typedef struct {
    uint64_t symbol_id;
    int64_t  position_qty;
    int64_t  avg_entry_price_x1e8;
    int64_t  realized_pnl_x1e8;
} paper_position_t;

typedef struct {
    paper_order_t   orders[256];
    size_t          order_count;
    paper_position_t positions[64];
    size_t          position_count;
    uint64_t        next_order_id;
} paper_engine_t;

static paper_position_t* find_position(paper_engine_t* eng, uint64_t symbol_id) {
    for (size_t i = 0; i < eng->position_count; i++) {
        if (eng->positions[i].symbol_id == symbol_id) return &eng->positions[i];
    }
    if (eng->position_count < 64) {
        paper_position_t* p = &eng->positions[eng->position_count++];
        p->symbol_id = symbol_id;
        p->position_qty = 0;
        p->avg_entry_price_x1e8 = 0;
        p->realized_pnl_x1e8 = 0;
        return p;
    }
    return 0;
}

static void apply_fill(paper_engine_t* eng, uint64_t order_id, int64_t fill_qty, uint64_t fill_price_x1e8) {
    for (size_t i = 0; i < eng->order_count; i++) {
        paper_order_t* o = &eng->orders[i];
        if (o->order_id == order_id && o->qty_filled < o->qty_requested) {
            int64_t remaining = o->qty_requested - o->qty_filled;
            int64_t actual_fill = fill_qty < remaining ? fill_qty : remaining;
            o->qty_filled += actual_fill;

            paper_position_t* pos = find_position(eng, o->symbol_id);
            if (!pos) return;

            if (o->is_buy) {
                if (pos->position_qty >= 0) {
                    int64_t new_qty = pos->position_qty + actual_fill;
                    if (new_qty != 0) {
                        pos->avg_entry_price_x1e8 = ((pos->avg_entry_price_x1e8 * pos->position_qty) +
                                                     (fill_price_x1e8 * actual_fill)) / new_qty;
                    }
                    pos->position_qty = new_qty;
                } else {
                    int64_t cover = actual_fill < -pos->position_qty ? actual_fill : -pos->position_qty;
                    pos->realized_pnl_x1e8 += (pos->avg_entry_price_x1e8 - fill_price_x1e8) * cover;
                    pos->position_qty += actual_fill;
                    if (pos->position_qty > 0) pos->avg_entry_price_x1e8 = fill_price_x1e8;
                }
            } else {
                if (pos->position_qty <= 0) {
                    int64_t new_qty = pos->position_qty - actual_fill;
                    if (new_qty != 0) {
                        pos->avg_entry_price_x1e8 = ((pos->avg_entry_price_x1e8 * -pos->position_qty) +
                                                     (fill_price_x1e8 * actual_fill)) / -new_qty;
                    }
                    pos->position_qty = new_qty;
                } else {
                    int64_t cover = actual_fill < pos->position_qty ? actual_fill : pos->position_qty;
                    pos->realized_pnl_x1e8 += (fill_price_x1e8 - pos->avg_entry_price_x1e8) * cover;
                    pos->position_qty -= actual_fill;
                    if (pos->position_qty < 0) pos->avg_entry_price_x1e8 = fill_price_x1e8;
                }
            }
            break;
        }
    }
}

static uint64_t place_order(paper_engine_t* eng, uint64_t symbol_id, int64_t qty, uint64_t price_x1e8, bool is_buy) {
    if (eng->order_count >= 256) return 0;
    uint64_t id = ++eng->next_order_id;
    paper_order_t* o = &eng->orders[eng->order_count++];
    o->order_id = id;
    o->symbol_id = symbol_id;
    o->qty_requested = qty;
    o->qty_filled = 0;
    o->price_x1e8 = price_x1e8;
    o->is_buy = is_buy;
    return id;
}

void test_partial_fill_scenarios(void) {
    paper_engine_t eng = {0};

    uint64_t buy_id = place_order(&eng, 1, 1000, 5000000000ULL, true);
    apply_fill(&eng, buy_id, 300, 5000000000ULL);
    apply_fill(&eng, buy_id, 400, 5010000000ULL);
    apply_fill(&eng, buy_id, 300, 4990000000ULL);

    paper_position_t* pos = find_position(&eng, 1);
    if (pos->position_qty != 1000) return;

    uint64_t sell_id = place_order(&eng, 1, 500, 5020000000ULL, false);
    apply_fill(&eng, sell_id, 200, 5020000000ULL);
    apply_fill(&eng, sell_id, 300, 5030000000ULL);

    if (pos->position_qty != 500) return;
    if (pos->realized_pnl_x1e8 <= 0) return;

    uint64_t short_id = place_order(&eng, 2, 1000, 3000000000ULL, false);
    apply_fill(&eng, short_id, 600, 3000000000ULL);
    apply_fill(&eng, short_id, 400, 2990000000ULL);

    paper_position_t* short_pos = find_position(&eng, 2);
    if (short_pos->position_qty != -1000) return;

    uint64_t cover_id = place_order(&eng, 2, 1000, 2980000000ULL, true);
    apply_fill(&eng, cover_id, 1000, 2980000000ULL);

    if (short_pos->position_qty != 0) return;
    if (short_pos->realized_pnl_x1e8 <= 0) return;
}
