#include <stdint.h>

// Define the fitness function structure
typedef struct {
    float kraken_weight;
    float gemini_weight;
    float groq_weight;
    float openrouter_weight;
} FitnessWeights;

// Function to calculate the weighted fitness score
float calculate_fitness(float kraken_score, float gemini_score, float groq_score, float openrouter_score, FitnessWeights weights) {
    return (kraken_score * weights.kraken_weight +
            gemini_score * weights.gemini_weight +
            groq_score * weights.groq_weight +
            openrouter_score * weights.openrouter_weight);
}

// Example usage of the fitness function
int main() {
    FitnessWeights weights = {0.4f, 0.3f, 0.2f, 0.1f};
    float kraken_score = 90.0f;
    float gemini_score = 85.0f;
    float groq_score = 95.0f;
    float openrouter_score = 80.0f;

    float total_fitness = calculate_fitness(kraken_score, gemini_score, groq_score, openrouter_score, weights);
    printf("Total Fitness Score: %f\n", total_fitness);

    return 0;
}
