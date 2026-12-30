#include <stdint.h>
#include <stdbool.h>
#include <string.h>
#include "cios_test.h"
#include "paper_krakenbot.h"

static void test_slippage_zero_volume(void) {
    paper_order_t order = {
        .side = PAPER_SIDE_BUY,
        .price = 100000000,
        .quantity = 1000000,
        .fee_bps = 10
    };
    paper_book_t book = {0};
    book.asks[0].price = 100000000;
    book.asks[0].quantity = 0;
    book.ask_depth = 1;

    paper_fill_t fill = paper_simulate_fill(&order, &book);
    CIOS_ASSERT(fill.filled_quantity == 0);
    CIOS_ASSERT(fill.avg_price == 0);
    CIOS_ASSERT(fill.fee_paid == 0);
}

static void test_slippage_partial_fill(void) {
    paper_order_t order = {
        .side = PAPER_SIDE_BUY,
        .price = 100000000,
        .quantity = 1000000,
        .fee_bps = 10
    };
    paper_book_t book = {0};
    book.asks[0].price = 100000000;
    book.asks[0].quantity = 500000;
    book.ask_depth = 1;

    paper_fill_t fill = paper_simulate_fill(&order, &book);
    CIOS_ASSERT(fill.filled_quantity == 500000);
    CIOS_ASSERT(fill.avg_price == 100000000);
    CIOS_ASSERT(fill.fee_paid == (500000 * 100000000 / 10000) * 10 / 10000);
}

static void test_slippage_multi_level(void) {
    paper_order_t order = {
        .side = PAPER_SIDE_BUY,
        .price = 100000000,
        .quantity = 2000000,
        .fee_bps = 10
    };
    paper_book_t book = {0};
    book.asks[0].price = 100000000;
    book.asks[0].quantity = 500000;
    book.asks[1].price = 100000100;
    book.asks[1].quantity = 1000000;
    book.asks[2].price = 100000200;
    book.asks[2].quantity = 1000000;
    book.ask_depth = 3;

    paper_fill_t fill = paper_simulate_fill(&order, &book);
    CIOS_ASSERT(fill.filled_quantity == 2000000);
    uint64_t expected_cost = 500000 * 100000000 + 1000000 * 100000100 + 500000 * 100000200;
    CIOS_ASSERT(fill.avg_price == expected_cost / 2000000);
    CIOS_ASSERT(fill.fee_paid == (expected_cost / 10000) * 10 / 10000);
}

static void test_slippage_sell_side(void) {
    paper_order_t order = {
        .side = PAPER_SIDE_SELL,
        .price = 100000000,
        .quantity = 1500000,
        .fee_bps = 10
    };
    paper_book_t book = {0};
    book.bids[0].price = 100000000;
    book.bids[0].quantity = 500000;
    book.bids[1].price = 99999900;
    book.bids[1].quantity = 1000000;
    book.bid_depth = 2;

    paper_fill_t fill = paper_simulate_fill(&order, &book);
    CIOS_ASSERT(fill.filled_quantity == 1500000);
    uint64_t expected_revenue = 500000 * 100000000 + 1000000 * 99999900;
    CIOS_ASSERT(fill.avg_price == expected_revenue / 1500000);
    CIOS_ASSERT(fill.fee_paid == (expected_revenue / 10000) * 10 / 10000);
}

static void test_fee_model_maker_taker(void) {
    paper_order_t order = {
        .side = PAPER_SIDE_BUY,
        .price = 100000000,
        .quantity = 1000000,
        .fee_bps = 5,
        .is_maker = true
    };
    paper_book_t book = {0};
    book.asks[0].price = 100000000;
    book.asks[0].quantity = 1000000;
    book.ask_depth = 1;

    paper_fill_t fill = paper_simulate_fill(&order, &book);
    CIOS_ASSERT(fill.fee_paid == (1000000 * 100000000 / 10000) * 5 / 10000);

    order.is_maker = false;
    order.fee_bps = 10;
    fill = paper_simulate_fill(&order, &book);
    CIOS_ASSERT(fill.fee_paid == (1000000 * 100000000 / 10000) * 10 / 10000);
}

static void test_edge_case_price_limit_not_crossed(void) {
    paper_order_t order = {
        .side = PAPER_SIDE_BUY,
        .price = 99999900,
        .quantity = 1000000,
        .fee_bps = 10
    };
    paper_book_t book = {0};
    book.asks[0].price = 100000000;
    book.asks[0].quantity = 1000000;
    book.ask_depth = 1;

    paper_fill_t fill = paper_simulate_fill(&order, &book);
    CIOS_ASSERT(fill.filled_quantity == 0);
    CIOS_ASSERT(fill.avg_price == 0);
}

static void test_edge_case_exact_quantity_match(void) {
    paper_order_t order = {
        .side = PAPER_SIDE_BUY,
        .price = 100000000,
        .quantity = 1000000,
        .fee_bps = 10
    };
    paper_book_t book = {0};
    book.asks[0].price = 100000000;
    book.asks[0].quantity = 1000000;
    book.ask_depth = 1;

    paper_fill_t fill = paper_simulate_fill(&order, &book);
    CIOS_ASSERT(fill.filled_quantity == 1000000);
    CIOS_ASSERT(fill.avg_price == 100000000);
}

static void test_edge_case_overflow_protection(void) {
    paper_order_t order = {
        .side = PAPER_SIDE_BUY,
        .price = UINT64_MAX / 2,
        .quantity = UINT64_MAX / 2,
        .fee_bps = 10000
    };
    paper_book_t book = {0};
    book.asks[0].price = UINT64_MAX / 2;
    book.asks[0].quantity = UINT64_MAX / 2;
    book.ask_depth = 1;

    paper_fill_t fill = paper_simulate_fill(&order, &book);
    CIOS_ASSERT(fill.filled_quantity == UINT64_MAX / 2);
    CIOS_ASSERT(fill.fee_paid <= UINT64_MAX);
}

int main(void) {
    cios_test_init();
    cios_test_run(test_slippage_zero_volume, "slippage_zero_volume");
    cios_test_run(test_slippage_partial_fill, "slippage_partial_fill");
    cios_test_run(test_slippage_multi_level, "slippage_multi_level");
    cios_test_run(test_slippage_sell_side, "slippage_sell_side");
    cios_test_run(test_fee_model_maker_taker, "fee_model_maker_taker");
    cios_test_run(test_edge_case_price_limit_not_crossed, "price_limit_not_crossed");
    cios_test_run(test_edge_case_exact_quantity_match, "exact_quantity_match");
    cios_test_run(test_edge_case_overflow_protection, "overflow_protection");
    return cios_test_summary();
}
