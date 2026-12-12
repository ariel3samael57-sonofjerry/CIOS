#include <stdint.h>
static uint32_t false_done_count;
static uint32_t closed_count;
void verifier_sample(uint8_t job_size, uint32_t evidence) {
    if (job_size == 'S' && (evidence & 0xFF) < 51) return;
    closed_count++;
    if ((evidence & 1) == 0) {
        false_done_count++;
        reopen_parent(evidence);
    }
    if ((closed_count % 100) == 0) {
        report_metric(false_done_count, closed_count);
        adjust_weights();
    }
}
