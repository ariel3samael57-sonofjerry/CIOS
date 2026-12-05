#include <stdio.h>
#include <stdlib.h>
#include <time.h>

// Function to inject Monte-Carlo noise into backtest data
void inject_noise(double *data, size_t length, double noise_level) {
    srand(time(NULL));
    for (size_t i = 0; i < length; ++i) {
        double noise = ((double)rand() / RAND_MAX) * noise_level;
        data[i] += noise;
    }
}

int main(int argc, char *argv[]) {
    if (argc != 4) {
        fprintf(stderr, "Usage: %s <input_file> <output_file> <noise_level>\n", argv[0]);
        return 1;
    }

    FILE *input = fopen(argv[1], "r");
    if (!input) {
        perror("Failed to open input file");
        return 1;
    }

    FILE *output = fopen(argv[2], "w");
    if (!output) {
        perror("Failed to open output file");
        fclose(input);
        return 1;
    }

    double noise_level = atof(argv[3]);
    double value;
    while (fscanf(input, "%lf", &value) == 1) {
        inject_noise(&value, 1, noise_level);
        fprintf(output, "%.2f\n", value);
    }

    fclose(input);
    fclose(output);
    return 0;
}
