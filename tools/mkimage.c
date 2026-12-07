#include <stdio.h>
#include <stdlib.h>

int main(int argc, char *argv[]) {
    if (argc < 2) {
        fprintf(stderr, "Usage: %s <input_file>\n", argv[0]);
        return 1;
    }

    FILE *input = fopen(argv[1], "r");
    if (!input) {
        perror("Failed to open input file");
        return 1;
    }

    // Simulate reading from the input file
    char buffer[1024];
    while (fgets(buffer, sizeof(buffer), input)) {
        printf("%s", buffer);
    }

    fclose(input);
    return 0;
}
