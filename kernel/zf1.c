#include <stdint.h>

enum failure_class { JOB=1, SERVICE, TIMER, GATE, PR };

void zf1_record(enum failure_class c, const char *root, const char *prevent) {
    (void)c; (void)root; (void)prevent;
}

int zf1_queue_repair(enum failure_class c) {
    return c != 0 ? 1 : 0;
}
