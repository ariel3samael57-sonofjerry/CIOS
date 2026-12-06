#include "cios-model.h"

static double calculate_profit_factor(double current_value, double initial_value) {
    return current_value > initial_value ? (current_value - initial_value) / initial_value : 0;
}

static double calculate_recovery_factor(double current_value, double worst_value) {
    return current_value < worst_value ? (worst_value - current_value) / worst_value : 0;
}

void extend_paper_evolve_fitness(struct fitness_evaluator *evaluator, double current_value, double initial_value, double worst_value) {
    if (!evaluator || !evaluator->profit_factor_weight || !evaluator->recovery_factor_weight) {
        return;
    }

    double profit_factor = calculate_profit_factor(current_value, initial_value);
    double recovery_factor = calculate_recovery_factor(current_value, worst_value);

    evaluator->total_fitness += profit_factor * evaluator->profit_factor_weight;
    evaluator->total_fitness += recovery_factor * evaluator->recovery_factor_weight;
}

int main() {
    struct fitness_evaluator evaluator = {0};
    evaluator.profit_factor_weight = 0.5;
    evaluator.recovery_factor_weight = 0.5;

    extend_paper_evolve_fitness(&evaluator, 1500.0, 1000.0, 500.0);

    printf("Total Fitness: %f\n", evaluator.total_fitness);

    return 0;
}
