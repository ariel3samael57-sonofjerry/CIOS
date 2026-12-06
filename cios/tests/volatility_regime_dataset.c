#include <stdio.h>
#include <stdlib.h>
#include <time.h>

// Function to generate synthetic volatility regime dataset
void generate_volatility_regime_dataset() {
    // Seed the random number generator
    srand(time(NULL));

    // Define the number of data points
    int num_data_points = 1000;

    // Open a file to store the dataset
    FILE *file = fopen("volatility_regimes.txt", "w");
    if (file == NULL) {
        perror("Error opening file");
        return;
    }

    // Generate and write synthetic data
    for (int i = 0; i < num_data_points; i++) {
        double volatility = ((double)rand() / RAND_MAX) * 0.1; // Random volatility between 0 and 0.1
        fprintf(file, "%d %f\n", i, volatility);
    }

    // Close the file
    fclose(file);

    printf("Volatility regime dataset generated successfully.\n");
}

int main() {
    generate_volatility_regime_dataset();
    return 0;
}
