#include <stdint.h>
#include <stdbool.h>
#include <string.h>

typedef struct {
    double impact;
    double effort;
    double risk;
    double security;
    double forex;
    double income;
    uint32_t age_days;
    bool dependency_met;
    bool backend_available;
    bool hardware_fit;
    bool evidence_gate_passed;
} PriorityInput;

typedef struct {
    double score;
    bool eligible;
    char reason[64];
} PriorityResult;

static double clamp01(double v) {
    if (v < 0.0) return 0.0;
    if (v > 1.0) return 1.0;
    return v;
}

static void set_reason(char *buf, size_t size, const char *msg) {
    size_t len = strlen(msg);
    if (len >= size) len = size - 1;
    memcpy(buf, msg, len);
    buf[len] = '\0';
}

PriorityResult priority_score(const PriorityInput *in) {
    PriorityResult res;
    res.score = 0.0;
    res.eligible = false;
    set_reason(res.reason, sizeof(res.reason), "ineligible");

    if (!in->evidence_gate_passed) {
        set_reason(res.reason, sizeof(res.reason), "evidence gate failed");
        return res;
    }
    if (!in->backend_available) {
        set_reason(res.reason, sizeof(res.reason), "backend unavailable");
        return res;
    }
    if (!in->hardware_fit) {
        set_reason(res.reason, sizeof(res.reason), "hardware mismatch");
        return res;
    }
    if (!in->dependency_met) {
        set_reason(res.reason, sizeof(res.reason), "dependency unmet");
        return res;
    }

    double impact = clamp01(in->impact);
    double effort = clamp01(in->effort);
    double risk = clamp01(in->risk);
    double security = clamp01(in->security);
    double forex = clamp01(in->forex);
    double income = clamp01(in->income);

    double base = 0.30 * impact + 0.20 * (1.0 - effort) + 0.15 * (1.0 - risk) +
                 0.15 * security + 0.10 * forex + 0.10 * income;

    double age_factor = 1.0;
    if (in->age_days > 30) {
        age_factor = 0.9;
    } else if (in->age_days > 7) {
        age_factor = 0.95;
    }

    res.score = base * age_factor;
    res.eligible = true;
    set_reason(res.reason, sizeof(res.reason), "eligible");
    return res;
}

int priority_compare(const PriorityResult *a, const PriorityResult *b) {
    if (!a->eligible && !b->eligible) return 0;
    if (!a->eligible) return -1;
    if (!b->eligible) return 1;
    if (a->score > b->score) return 1;
    if (a->score < b->score) return -1;
    return 0;
}

void priority_rank(PriorityResult *arr, size_t n) {
    for (size_t i = 0; i < n; i++) {
        size_t max_idx = i;
        for (size_t j = i + 1; j < n; j++) {
            if (priority_compare(&arr[j], &arr[max_idx]) > 0) {
                max_idx = j;
            }
        }
        if (max_idx != i) {
            PriorityResult tmp = arr[i];
            arr[i] = arr[max_idx];
            arr[max_idx] = tmp;
        }
    }
}

bool priority_audit(const PriorityInput *in, const PriorityResult *out) {
    if (!in->evidence_gate_passed && out->eligible) return false;
    if (!in->backend_available && out->eligible) return false;
    if (!in->hardware_fit && out->eligible) return false;
    if (!in->dependency_met && out->eligible) return false;
    if (out->eligible && out->score < 0.0) return false;
    if (out->eligible && out->score > 1.0) return false;
    return true;
}

const char *priority_explain(const PriorityResult *r) {
    return r->reason;
}
