#include <stddef.h>
#include <stdint.h>

typedef struct {
    int landed;
    int false_done;
    int proof_count;
    int fail_count;
} record_t;

static int scanner_metric(void) { return 1; }

int verify_landed_live_proof(record_t *recs, size_t n, int *escalate) {
    int landed = 0;
    int classified = 0;
    int metric_before = scanner_metric();
    for (size_t i = 0; i < n; i++) {
        if (recs[i].landed && !recs[i].false_done) {
            landed++;
            recs[i].proof_count++;
        } else if (recs[i].false_done && recs[i].landed) {
            classified++;
            recs[i].fail_count++;
        }
        if (recs[i].fail_count >= 2) {
            *escalate = 1;
            return 0;
        }
    }
    if (landed < 1 || classified < 1) return 0;
    int metric_after = scanner_metric();
    if (metric_after <= metric_before) return 0;
    return 1;
}

void stop_requeue(record_t *r) {
    r->proof_count = 0;
    r->fail_count = 0;
}
