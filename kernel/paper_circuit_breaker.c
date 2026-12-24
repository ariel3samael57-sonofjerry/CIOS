// Paper trading circuit breaker: halts trading when cumulative losses exceed a threshold.
// Freestanding C11, no libc dependencies.

#include <stdbool.h>

static double cumulative_loss = 0.0;
static double loss_threshold = 0.0;

// Set the loss threshold for the current session.
void pcb_set_loss_threshold(double threshold) {
    loss_threshold = threshold;
}

// Record the profit of a trade. Positive profit does not affect loss; negative profit adds to loss.
void pcb_record_trade(double profit) {
    if (profit < 0.0) {
        cumulative_loss += -profit;
    }
}

// Return true if cumulative losses have reached or exceeded the threshold.
bool pcb_should_halt(void) {
    return (loss_threshold > 0.0) && (cumulative_loss >= loss_threshold);
}

// Reset the circuit breaker state (e.g., at session start).
void pcb_reset(void) {
    cumulative_loss = 0.0;
    loss_threshold = 0.0;
}

