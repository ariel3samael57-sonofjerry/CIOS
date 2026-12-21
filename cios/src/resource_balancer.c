#include <stdint.h>
#include <stdbool.h>

typedef enum {
    RB_CLASS_FOREX = 0,
    RB_CLASS_SECURITY,
    RB_CLASS_GENERAL,
    RB_CLASS_HARVEST,
    RB_CLASS_COUNT
} rb_class_t;

typedef struct {
    uint32_t runnable;
    uint32_t wait_ms;
    uint32_t deadline_ms;
} rb_class_state_t;

typedef struct {
    rb_class_state_t state[RB_CLASS_COUNT];
    uint32_t total_cpu;
    uint32_t total_gpu;
} rb_ctx_t;

static uint32_t rb_necessity(const rb_class_state_t *s) {
    uint32_t base = 0;
    switch (s - &((const rb_class_state_t[RB_CLASS_COUNT]){0})[0]) {
        case RB_CLASS_FOREX: base = 100; break;
        case RB_CLASS_SECURITY: base = 90; break;
        case RB_CLASS_GENERAL: base = 50; break;
        case RB_CLASS_HARVEST: base = 10; break;
        default: base = 0; break;
    }
    uint32_t wait_factor = s->wait_ms / 1000;
    uint32_t deadline_factor = (s->deadline_ms > 0) ? (10000 / s->deadline_ms) : 0;
    return base + wait_factor + deadline_factor;
}

void rb_compute_weights(rb_ctx_t *ctx, uint32_t weights[RB_CLASS_COUNT], uint32_t gpu_alloc[RB_CLASS_COUNT]) {
    uint32_t total_necessity = 0;
    for (int i = 0; i < RB_CLASS_COUNT; i++) {
        if (ctx->state[i].runnable > 0) {
            total_necessity += rb_necessity(&ctx->state[i]);
        }
    }

    if (total_necessity == 0) {
        for (int i = 0; i < RB_CLASS_COUNT; i++) {
            weights[i] = 0;
            gpu_alloc[i] = 0;
        }
        return;
    }

    uint32_t cpu_sum = 0;
    for (int i = 0; i < RB_CLASS_COUNT; i++) {
        if (ctx->state[i].runnable > 0) {
            uint32_t n = rb_necessity(&ctx->state[i]);
            weights[i] = (n * ctx->total_cpu) / total_necessity;
            cpu_sum += weights[i];
        } else {
            weights[i] = 0;
        }
    }

    if (cpu_sum > 0 && cpu_sum != ctx->total_cpu) {
        uint32_t diff = (cpu_sum > ctx->total_cpu) ? (cpu_sum - ctx->total_cpu) : (ctx->total_cpu - cpu_sum);
        int max_idx = 0;
        uint32_t max_w = 0;
        for (int i = 0; i < RB_CLASS_COUNT; i++) {
            if (weights[i] > max_w) {
                max_w = weights[i];
                max_idx = i;
            }
        }
        if (cpu_sum > ctx->total_cpu) {
            weights[max_idx] -= diff;
        } else {
            weights[max_idx] += diff;
        }
    }

    uint32_t gpu_sum = 0;
    for (int i = 0; i < RB_CLASS_COUNT; i++) {
        if (ctx->state[i].runnable > 0) {
            uint32_t n = rb_necessity(&ctx->state[i]);
            gpu_alloc[i] = (n * ctx->total_gpu) / total_necessity;
            gpu_sum += gpu_alloc[i];
        } else {
            gpu_alloc[i] = 0;
        }
    }

    if (gpu_sum > 0 && gpu_sum != ctx->total_gpu) {
        uint32_t diff = (gpu_sum > ctx->total_gpu) ? (gpu_sum - ctx->total_gpu) : (ctx->total_gpu - gpu_sum);
        int max_idx = 0;
        uint32_t max_g = 0;
        for (int i = 0; i < RB_CLASS_COUNT; i++) {
            if (gpu_alloc[i] > max_g) {
                max_g = gpu_alloc[i];
                max_idx = i;
            }
        }
        if (gpu_sum > ctx->total_gpu) {
            gpu_alloc[max_idx] -= diff;
        } else {
            gpu_alloc[max_idx] += diff;
        }
    }
}

bool rb_check_starvation(const rb_ctx_t *ctx, uint32_t bound_ms) {
    for (int i = 0; i < RB_CLASS_COUNT; i++) {
        if (ctx->state[i].runnable > 0 && ctx->state[i].wait_ms > bound_ms) {
            return false;
        }
    }
    return true;
}

void rb_apply_floor(rb_ctx_t *ctx, uint32_t weights[RB_CLASS_COUNT]) {
    uint32_t harvest_floor = 1;
    if (ctx->state[RB_CLASS_HARVEST].runnable > 0) {
        bool higher_idle = true;
        for (int i = 0; i < RB_CLASS_HARVEST; i++) {
            if (ctx->state[i].runnable > 0) {
                higher_idle = false;
                break;
            }
        }
        if (higher_idle && weights[RB_CLASS_HARVEST] < harvest_floor) {
            weights[RB_CLASS_HARVEST] = harvest_floor;
        }
    }
}

void rb_update_state(rb_ctx_t *ctx, rb_class_t cls, uint32_t runnable, uint32_t wait_ms, uint32_t deadline_ms) {
    ctx->state[cls].runnable = runnable;
    ctx->state[cls].wait_ms = wait_ms;
    ctx->state[cls].deadline_ms = deadline_ms;
}

void rb_init(rb_ctx_t *ctx, uint32_t total_cpu, uint32_t total_gpu) {
    ctx->total_cpu = total_cpu;
    ctx->total_gpu = total_gpu;
    for (int i = 0; i < RB_CLASS_COUNT; i++) {
        ctx->state[i].runnable = 0;
        ctx->state[i].wait_ms = 0;
        ctx->state[i].deadline_ms = 0;
    }
}
