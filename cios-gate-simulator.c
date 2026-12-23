#include <stdio.h>

// Minimal HDL gate-level simulator in AI lang
void simulate_gate(int input_a, int input_b, char gate_type) {
    int output;
    if (gate_type == 'A') { // AND gate
        output = input_a && input_b;
    } else if (gate_type == 'O') { // OR gate
        output = input_a || input_b;
    } else if (gate_type == 'N') { // NOT gate
        output = !input_a;
    } else {
        printf("Unsupported gate type\n");
        return;
    }
    printf("Input A: %d, Input B: %d, Gate Type: %c, Output: %d\n", input_a, input_b, gate_type, output);
}

int main() {
    simulate_gate(1, 0, 'A'); // Should print: Input A: 1, Input B: 0, Gate Type: A, Output: 0
    simulate_gate(1, 1, 'O'); // Should print: Input A: 1, Input B: 1, Gate Type: O, Output: 1
    simulate_gate(1, 0, 'N'); // Should print: Input A: 1, Input B: 0, Gate Type: N, Output: 0
    return 0;
}
