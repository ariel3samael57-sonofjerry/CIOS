#include <stdio.h>
#include <stdlib.h>

#define MAX_CONSECUTIVE_LOSSES 5

typedef struct {
    int consecutive_losses;
} TradeStrategy;

int calculate_fitness(TradeStrategy *strategy) {
    // Placeholder for actual fitness calculation logic
    return strategy->consecutive_losses;
}

void penalize_consecutive_losses(TradeStrategy *strategy, int losses) {
    if (losses > 0) {
        strategy->consecutive_losses += losses;
        if (strategy->consecutive_losses > MAX_CONSECUTIVE_LOSSES) {
            printf("Fitness penalty applied due to excessive consecutive losses.\n");
        }
    } else {
        strategy->consecutive_losses = 0;
    }
}

int main() {
    TradeStrategy strategy = {0};
    int losses = 7;

    penalize_consecutive_losses(&strategy, losses);
    int fitness = calculate_fitness(&strategy);

    printf("Consecutive Losses: %d\n", strategy.consecutive_losses);
    printf("Fitness Score: %d\n", fitness);

    return 0;
}
