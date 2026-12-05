#include <math.h>
#include <stdint.h>

typedef struct {
    double annual_return;
    double max_drawdown;
} calmar_input_t;

double calmar_ratio(const calmar_input_t *input) {
    if (input == 0) {
        return 0.0;
    }

    double dd = input->max_drawdown;
    if (dd < 0.0) {
        dd = -dd;
    }

    if (dd < 1e-12) {
        if (input->annual_return > 0.0) {
            return 1e12;
        }
        return 0.0;
    }

    return input->annual_return / dd;
}

double fitness_weight_calmar(const calmar_input_t *input, double weight) {
    if (input == 0) {
        return 0.0;
    }

    double ratio = calmar_ratio(input);
    if (ratio < 0.0) {
        return 0.0;
    }

    if (ratio > 1e12) {
        ratio = 1e12;
    }

    return ratio * weight;
}

double fitness_combine_calmar(double base_fitness, const calmar_input_t *input, double calmar_weight) {
    return base_fitness + fitness_weight_calmar(input, calmar_weight);
}
