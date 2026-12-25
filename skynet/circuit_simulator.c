#include <stdio.h>

// Simple circuit simulator using ENGRES HDL
typedef struct {
    int input;
    int output;
} Circuit;

void simulateCircuit(Circuit *circuit) {
    // Basic logic gate simulation
    if (circuit->input == 1) {
        circuit->output = 1;
    } else {
        circuit->output = 0;
    }
}

int main() {
    Circuit myCircuit = {1, 0};
    simulateCircuit(&myCircuit);
    printf("Input: %d, Output: %d\n", myCircuit.input, myCircuit.output);

    Circuit anotherCircuit = {0, 0};
    simulateCircuit(&anotherCircuit);
    printf("Input: %d, Output: %d\n", anotherCircuit.input, anotherCircuit.output);

    return 0;
}

