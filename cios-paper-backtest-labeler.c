#include <stdio.h>
#include <stdlib.h>

// Function to add triple-barrier labeling to paper backtest labels
void add_triple_barrier_labeling(char *label) {
    // Example implementation: append "_triplebarrier" to the label
    char *new_label = realloc(label, strlen(label) + 15);
    if (new_label == NULL) {
        fprintf(stderr, "Memory allocation failed\n");
        exit(EXIT_FAILURE);
    }
    strcat(new_label, "_triplebarrier");
    strcpy(label, new_label);
}

int main() {
    char label[] = "paper_backtest";
    printf("Original Label: %s\n", label);
    add_triple_barrier_labeling(label);
    printf("Label with Triple Barrier: %s\n", label);
    return 0;
}

