#include <stdint.h>
#include <stdio.h>

typedef struct {
    uint8_t *code;
    size_t code_size;
} BytecodeProgram;

int interpret_bytecode(BytecodeProgram *program) {
    // Simple bytecode interpreter logic goes here
    printf("Interpreting bytecode of size %zu\n", program->code_size);
    return 0;
}

void load_bytecode(BytecodeProgram *program, const char *filename) {
    FILE *file = fopen(filename, "rb");
    if (!file) {
        perror("Failed to open bytecode file");
        return;
    }
    fseek(file, 0, SEEK_END);
    program->code_size = ftell(file);
    fseek(file, 0, SEEK_SET);
    program->code = malloc(program->code_size);
    fread(program->code, 1, program->code_size, file);
    fclose(file);
}

void free_bytecode(BytecodeProgram *program) {
    free(program->code);
}
