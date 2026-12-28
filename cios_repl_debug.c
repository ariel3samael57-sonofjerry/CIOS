#include <stdio.h>
#include <string.h>
#include <stdlib.h>

typedef struct {
    const char *name;
    const char *value;
} Variable;

typedef struct {
    Variable vars[16];
    int var_count;
    int line_no;
    int paused;
} DebugState;

static DebugState state;

void debug_init(void) {
    state.var_count = 0;
    state.line_no = 0;
    state.paused = 0;
}

void debug_set_var(const char *name, const char *value) {
    if (state.var_count < 16) {
        state.vars[state.var_count].name = name;
        state.vars[state.var_count].value = value;
        state.var_count++;
    }
}

void debug_pause(int line) {
    state.line_no = line;
    state.paused = 1;
}

void debug_resume(void) {
    state.paused = 0;
}

int debug_is_paused(void) {
    return state.paused;
}

void debug_print_state(void) {
    if (!state.paused) {
        printf("Debugger: running\n");
        return;
    }
    printf("Debugger: paused at line %d\n", state.line_no);
    printf("Variables:\n");
    for (int i = 0; i < state.var_count; i++) {
        printf("  %s = %s\n", state.vars[i].name, state.vars[i].value);
    }
}

const char *debug_get_var(const char *name) {
    for (int i = 0; i < state.var_count; i++) {
        if (strcmp(state.vars[i].name, name) == 0) {
            return state.vars[i].value;
        }
    }
    return NULL;
}

void debug_clear_vars(void) {
    state.var_count = 0;
}

int main(void) {
    debug_init();
    
    // Simulate execution
    debug_set_var("x", "42");
    debug_set_var("y", "hello");
    
    debug_pause(10);
    
    if (!debug_is_paused()) {
        fprintf(stderr, "FAIL: expected paused\n");
        return 1;
    }
    
    const char *x_val = debug_get_var("x");
    if (x_val == NULL || strcmp(x_val, "42") != 0) {
        fprintf(stderr, "FAIL: x should be 42\n");
        return 1;
    }
    
    const char *y_val = debug_get_var("y");
    if (y_val == NULL || strcmp(y_val, "hello") != 0) {
        fprintf(stderr, "FAIL: y should be hello\n");
        return 1;
    }
    
    const char *z_val = debug_get_var("z");
    if (z_val != NULL) {
        fprintf(stderr, "FAIL: z should not exist\n");
        return 1;
    }
    
    debug_print_state();
    
    debug_resume();
    
    if (debug_is_paused()) {
        fprintf(stderr, "FAIL: expected running\n");
        return 1;
    }
    
    debug_clear_vars();
    
    if (state.var_count != 0) {
        fprintf(stderr, "FAIL: vars should be cleared\n");
        return 1;
    }
    
    // Test pause/resume cycle
    debug_set_var("a", "1");
    debug_pause(20);
    
    if (state.line_no != 20) {
        fprintf(stderr, "FAIL: line should be 20\n");
        return 1;
    }
    
    debug_resume();
    
    if (debug_is_paused()) {
        fprintf(stderr, "FAIL: should be running after resume\n");
        return 1;
    }
    
    printf("PASS: all debugger tests passed\n");
    return 0;
}
