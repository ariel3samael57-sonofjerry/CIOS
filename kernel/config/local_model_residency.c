#include <stdio.h>
#include <stdlib.h>

// Function to check if a model is resident
int is_model_resident(int model_size) {
    // Placeholder implementation
    return model_size <= 4 * 1024 * 1024 * 1024; // 4GB
}

// Function to ensure only one model greater than 4GB is resident
void ensure_single_large_model() {
    int model_sizes[] = {5 * 1024 * 1024 * 1024, 2 * 1024 * 1024 * 1024}; // Example sizes
    int num_models = sizeof(model_sizes) / sizeof(model_sizes[0]);

    for (int i = 0; i < num_models; i++) {
        if (is_model_resident(model_sizes[i])) {
            printf("Model %d is resident.\n", i);
            // Ensure no other large model is resident
            for (int j = 0; j < num_models; j++) {
                if (i != j && is_model_resident(model_sizes[j])) {
                    printf("Error: More than one large model resident.\n");
                    exit(1);
                }
            }
        }
    }
}
