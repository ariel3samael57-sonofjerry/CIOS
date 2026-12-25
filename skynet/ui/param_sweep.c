#include <stdio.h>
#include <string.h>
#include <stdint.h>

typedef struct {
    double start;
    double end;
    int steps;
    char name[32];
} ParamDef;

typedef struct {
    ParamDef params[4];
    int count;
    int current_idx;
    int total_combos;
    int completed;
    int active;
} SweepState;

static SweepState g_sweep;

static void render_header(void) {
    printf("\n\x1b[1;36m=== Kraken Bot Parameter Sweep (Paper) ===\x1b[0m\n");
    printf("Status: %s\n", g_sweep.active ? "RUNNING" : "IDLE");
    printf("Progress: %d/%d combos\n", g_sweep.completed, g_sweep.total_combos);
    printf("Current: %d\n", g_sweep.current_idx);
}

static void render_params(void) {
    printf("\n\x1b[1;33mParameters:\x1b[0m\n");
    for (int i = 0; i < g_sweep.count; i++) {
        printf("  %d. %s: %.4f -> %.4f (%d steps)\n",
               i + 1, g_sweep.params[i].name,
               g_sweep.params[i].start,
               g_sweep.params[i].end,
               g_sweep.params[i].steps);
    }
}

static void render_controls(void) {
    printf("\n\x1b[1;32mControls:\x1b[0m\n");
    printf("  [S]tart Sweep\n");
    printf("  [P]ause/Resume\n");
    printf("  [A]bort\n");
    printf("  [Q]uit\n");
}

static void render_results(void) {
    if (g_sweep.completed == 0) return;
    printf("\n\x1b[1;35mRecent Results:\x1b[0m\n");
    for (int i = g_sweep.completed - 1; i >= 0 && i >= g_sweep.completed - 5; i--) {
        printf("  Combo %d: PnL=%.4f, Sharpe=%.4f\n", i, 0.0, 0.0);
    }
}

void ui_sweep_init(void) {
    memset(&g_sweep, 0, sizeof(g_sweep));
    g_sweep.params[0].start = 0.001;
    g_sweep.params[0].end = 0.01;
    g_sweep.params[0].steps = 5;
    strcpy(g_sweep.params[0].name, "slippage");

    g_sweep.params[1].start = 1.0;
    g_sweep.params[1].end = 5.0;
    g_sweep.params[1].steps = 5;
    strcpy(g_sweep.params[1].name, "leverage");

    g_sweep.params[2].start = 0.01;
    g_sweep.params[2].end = 0.1;
    g_sweep.params[2].steps = 5;
    strcpy(g_sweep.params[2].name, "fee");

    g_sweep.count = 3;
    g_sweep.total_combos = 1;
    for (int i = 0; i < g_sweep.count; i++) {
        g_sweep.total_combos *= g_sweep.params[i].steps;
    }
}

void ui_sweep_render(void) {
    render_header();
    render_params();
    render_controls();
    render_results();
}

void ui_sweep_start(void) {
    if (g_sweep.active) return;
    g_sweep.active = 1;
    g_sweep.current_idx = 0;
    g_sweep.completed = 0;
    printf("\n\x1b[1;32mSweep started.\x1b[0m\n");
}

void ui_sweep_pause(void) {
    if (!g_sweep.active) return;
    g_sweep.active = 0;
    printf("\n\x1b[1;33mSweep paused.\x1b[0m\n");
}

void ui_sweep_abort(void) {
    if (!g_sweep.active) return;
    g_sweep.active = 0;
    g_sweep.current_idx = 0;
    g_sweep.completed = 0;
    printf("\n\x1b[1;31mSweep aborted.\x1b[0m\n");
}

void ui_sweep_step(void) {
    if (!g_sweep.active) return;
    if (g_sweep.current_idx >= g_sweep.total_combos) {
        g_sweep.active = 0;
        printf("\n\x1b[1;32mSweep complete.\x1b[0m\n");
        return;
    }
    g_sweep.current_idx++;
    g_sweep.completed++;
}

int ui_sweep_is_active(void) {
    return g_sweep.active;
}

int ui_sweep_get_progress(void) {
    if (g_sweep.total_combos == 0) return 0;
    return (g_sweep.completed * 100) / g_sweep.total_combos;
}

void ui_sweep_set_param(int idx, double start, double end, int steps, const char *name) {
    if (idx < 0 || idx >= 4) return;
    g_sweep.params[idx].start = start;
    g_sweep.params[idx].end = end;
    g_sweep.params[idx].steps = steps;
    if (name && strlen(name) < 32) {
        strcpy(g_sweep.params[idx].name, name);
    }
    if (idx >= g_sweep.count) {
        g_sweep.count = idx + 1;
    }
    g_sweep.total_combos = 1;
    for (int i = 0; i < g_sweep.count; i++) {
        g_sweep.total_combos *= g_sweep.params[i].steps;
    }
}
