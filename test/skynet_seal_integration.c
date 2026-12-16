#include "kernel/include/journal.h"
#include "seal/log.h"

int test_skynet_seal_integration(void) {
    skynet_journal_t j;
    seal_log_t l;
    skynet_journal_init(&j);
    seal_log_init(&l);
    skynet_journal_append(&j, "entry");
    seal_log_record(&l, skynet_journal_last(&j));
    return seal_log_verify(&l) && skynet_journal_count(&j) == 1;
}
