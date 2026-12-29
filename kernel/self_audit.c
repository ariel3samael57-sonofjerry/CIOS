#include "kernel.h"

void self_audit_repair_r2(void) {
    if (aging_blocked()) {
        clear_r2_deadend();
        reschedule_queue();
    }
}
