#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

typedef struct {
    int consecutive_losses;
    time_t last_loss_time;
} TradeState;

void update_trade_state(TradeState *state, int loss) {
    if (loss) {
        state->consecutive_losses++;
        state->last_loss_time = time(NULL);
    } else {
        state->consecutive_losses = 0;
    }
}

int should_pause_trading(TradeState *state, int max_consecutive_losses, int cooldown_period_seconds) {
    if (state->consecutive_losses >= max_consecutive_losses) {
        time_t now = time(NULL);
        return difftime(now, state->last_loss_time) < cooldown_period_seconds;
    }
    return 0;
}

int main() {
    TradeState trade_state = {0};
    int max_consecutive_losses = 3;
    int cooldown_period_seconds = 3600; // 1 hour

    // Simulate trades
    int losses[] = {1, 1, 1, 0, 1, 1};
    int num_losses = sizeof(losses) / sizeof(losses[0]);

    for (int i = 0; i < num_losses; i++) {
        update_trade_state(&trade_state, losses[i]);
        if (should_pause_trading(&trade_state, max_consecutive_losses, cooldown_period_seconds)) {
            printf("Pausing trading due to %d consecutive losses.\n", trade_state.consecutive_losses);
        } else {
            printf("Trading allowed.\n");
        }
    }

    return 0;
}
