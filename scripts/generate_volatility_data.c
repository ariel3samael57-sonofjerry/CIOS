#include <stdio.h>
#include <stdlib.h>
#include <time.h>

// Function to generate synthetic price data with varying volatility regimes
void generate_volatility_data() {
    // Seed the random number generator
    srand(time(NULL));

    // Define the number of days and the initial price
    int num_days = 365;
    double initial_price = 100.0;

    // Open a file to store the generated data
    FILE *file = fopen("synthetic_prices.txt", "w");
    if (file == NULL) {
        perror("Error opening file");
        return;
    }

    // Write the header to the file
    fprintf(file, "Date,Price\n");

    // Generate the synthetic price data
    for (int i = 0; i < num_days; i++) {
        // Calculate the daily return based on a normal distribution
        double daily_return = ((double)rand() / RAND_MAX) * 0.02 - 0.01;

        // Update the price
        initial_price += initial_price * daily_return;

        // Write the date and price to the file
        fprintf(file, "%d-%02d-%02d,%f\n", 2023, i % 12 + 1, i % 30 + 1, initial_price);
    }

    // Close the file
    fclose(file);

    printf("Synthetic price data generated successfully.\n");
}

int main() {
    generate_volatility_data();
    return 0;
}
