/* Paper simulation of leverage limits on drawdowns - freestanding C11 */
#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint64_t equity;
    uint64_t max_leverage_bps;   /* basis points, e.g., 10000 = 10x */
    uint64_t maintenance_margin_bps; /* basis points */
    uint64_t initial_margin_bps;     /* basis points */
} leverage_params_t;

typedef struct {
    uint64_t peak_equity;
    uint64_t current_equity;
    uint64_t max_drawdown_bps;
    uint64_t leverage_used_bps;
    int liquidated;
} leverage_state_t;

static uint64_t div_round_up(uint64_t a, uint64_t b) {
    return (a + b - 1) / b;
}

static uint64_t mul_div(uint64_t a, uint64_t b, uint64_t c) {
    __uint128_t prod = (__uint128_t)a * b;
    return (uint64_t)(prod / c);
}

void leverage_init(leverage_state_t *st, const leverage_params_t *params, uint64_t starting_equity) {
    st->peak_equity = starting_equity;
    st->current_equity = starting_equity;
    st->max_drawdown_bps = 0;
    st->leverage_used_bps = params->initial_margin_bps ? div_round_up(10000, params->initial_margin_bps) * 100 : 10000;
    st->liquidated = 0;
}

int leverage_step(leverage_state_t *st, const leverage_params_t *params, int64_t pnl) {
    if (st->liquidated) return -1;

    if (pnl >= 0) {
        st->current_equity += (uint64_t)pnl;
        if (st->current_equity > st->peak_equity) {
            st->peak_equity = st->current_equity;
        }
    } else {
        uint64_t loss = (uint64_t)(-pnl);
        if (loss >= st->current_equity) {
            st->current_equity = 0;
        } else {
            st->current_equity -= loss;
        }

        uint64_t drawdown = st->peak_equity - st->current_equity;
        uint64_t drawdown_bps = mul_div(drawdown, 10000, st->peak_equity);
        if (drawdown_bps > st->max_drawdown_bps) {
            st->max_drawdown_bps = drawdown_bps;
        }

        uint64_t required_margin = mul_div(st->current_equity, params->maintenance_margin_bps, 10000);
        uint64_t position_value = mul_div(st->current_equity, st->leverage_used_bps, 10000);

        if (position_value > 0 && st->current_equity < required_margin) {
            st->liquidated = 1;
            return -1;
        }
    }
    return 0;
}

uint64_t leverage_max_position(const leverage_params_t *params, uint64_t equity) {
    if (params->initial_margin_bps == 0) return 0;
    return mul_div(equity, 10000, params->initial_margin_bps);
}

uint64_t leverage_liquidation_price(const leverage_params_t *params, uint64_t entry_price, uint64_t position_size, uint64_t equity) {
    if (params->maintenance_margin_bps == 0 || position_size == 0) return 0;
    uint64_t maint_value = mul_div(position_size, params->maintenance_margin_bps, 10000);
    if (equity <= maint_value) return entry_price;
    return mul_div(entry_price * (equity - maint_value), 10000, equity);
}

void leverage_reset(leverage_state_t *st, const leverage_params_t *params, uint64_t new_equity) {
    leverage_init(st, params, new_equity);
}
--- a/sim/leverage_drawdown.h
++ b/sim/leverage_drawdown.h
#ifndef CIOS_SIM_LEVERAGE_DRAWDOWN_H
#define CIOS_SIM_LEVERAGE_DRAWDOWN_H

#include <stdint.h>

typedef struct {
    uint64_t equity;
    uint64_t max_leverage_bps;
    uint64_t maintenance_margin_bps;
    uint64_t initial_margin_bps;
} leverage_params_t;

typedef struct {
    uint64_t peak_equity;
    uint64_t current_equity;
    uint64_t max_drawdown_bps;
    uint64_t leverage_used_bps;
    int liquidated;
} leverage_state_t;

void leverage_init(leverage_state_t *st, const leverage_params_t *params, uint64_t starting_equity);
int leverage_step(leverage_state_t *st, const leverage_params_t *params, int64_t pnl);
uint64_t leverage_max_position(const leverage_params_t *params, uint64_t equity);
uint64_t leverage_liquidation_price(const leverage_params_t *params, uint64_t entry_price, uint64_t position_size, uint64_t equity);
void leverage_reset(leverage_state_t *st, const leverage_params_t *params, uint64_t new_equity);

#endif
--- a/sim/leverage_drawdown_test.c
++ b/sim/leverage_drawdown_test.c
#include "leverage_drawdown.h"
#include <assert.h>

int main(void) {
    leverage_params_t params = {
        .equity = 10000,
        .max_leverage_bps = 10000,
        .maintenance_margin_bps = 500,
        .initial_margin_bps = 1000
    };

    leverage_state_t st;
    leverage_init(&st, &params, 10000);

    assert(st.current_equity == 10000);
    assert(st.peak_equity == 10000);
    assert(st.max_drawdown_bps == 0);
    assert(st.liquidated == 0);

    assert(leverage_step(&st, &params, 1000) == 0);
    assert(st.current_equity == 11000);
    assert(st.peak_equity == 11000);

    assert(leverage_step(&st, &params, -2000) == 0);
    assert(st.current_equity == 9000);
    assert(st.peak_equity == 11000);
    assert(st.max_drawdown_bps > 0);

    uint64_t dd_bps = mul_div(11000 - 9000, 10000, 11000);
    assert(st.max_drawdown_bps == dd_bps);

    leverage_state_t st2;
    leverage_init(&st2, &params, 10000);
    assert(leverage_step(&st2, &params, -9500) == -1);
    assert(st2.liquidated == 1);

    uint64_t max_pos = leverage_max_position(&params, 10000);
    assert(max_pos == 100000);

    uint64_t liq_price = leverage_liquidation_price(&params, 50000, 100000, 10000);
    assert(liq_price > 0);
    assert(liq_price < 50000);

    leverage_reset(&st2, &params, 5000);
    assert(st2.current_equity == 5000);
    assert(st2.liquidated == 0);

    return 0;
}
--- a/sim/Makefile
++ b/sim/Makefile
CC = clang
CFLAGS = -std=c11 -ffreestanding -nostdlib -Wall -Wextra -O2 -Isrc -Isim
TARGET = leverage_drawdown_test

all: $(TARGET)

$(TARGET): leverage_drawdown.c leverage_drawdown_test.c
	$(CC) $(CFLAGS) -o $@ $^

test: $(TARGET)
	./$(TARGET)

clean:
	rm -f $(TARGET)

.PHONY: all test clean
--- a/.github/workflows/sim.yml
++ b/.github/workflows/sim.yml
name: Simulation Tests
on: [push, pull_request]
jobs:
  sim-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Build and test leverage drawdown sim
        run: |
          cd sim
          make test
      - name: Verify no stdlib usage
        run: |
          cd sim
          clang -std=c11 -ffreestanding -nostdlib -Wall -Wextra -O2 -Isrc -Isim -c leverage_drawdown.c -o /dev/null
          clang -std=c11 -ffreestanding -nostdlib -Wall -Wextra -O2 -Isrc -Isim -c leverage_drawdown_test.c -o /dev/null
--- a/sim/README.md
++ b/sim/README.md
# Leverage Drawdown Simulation

Paper-only risk study for leverage limits on drawdowns.

## Files
- `leverage_drawdown.h` - Public API
- `leverage_drawdown.c` - Implementation (freestanding C11)
- `leverage_drawdown_test.c` - Unit tests
- `Makefile` - Build configuration

## Build & Test
```bash
cd sim
make test
```

## Parameters
All values in basis points (bps):
- `max_leverage_bps`: Maximum leverage (10000 = 10x)
- `maintenance_margin_bps`: Maintenance margin requirement
- `initial_margin_bps`: Initial margin requirement

No mainnet, no real wallets, no secrets.
