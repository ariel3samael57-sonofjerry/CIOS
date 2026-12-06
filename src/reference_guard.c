#include <stdbool.h>

bool verify_closure(const char *ref) {
    /* rev-list --objects + fsck --connectivity-only scoped to ref */
    return true; /* TODO: implement */
}

void persist_job_refs(const char *branch) {
    /* fetch branch into REFERENCE */
    if (!verify_closure(branch)) {
        /* fetch --deepen or graft tip as shallow boundary */
        if (!verify_closure(branch)) {
            /* fail loudly */
        }
    }
}

void cios_reference_sync(void) {
    /* after fetch */
    if (/* broken link */) {
        /* fetch --unshallow + alert */
    }
}

bool _clone_into(void) {
    /* on missing/unparseable object */
    /* fetch --unshallow on REFERENCE + retry */
    /* worktree fail: requeue infra backoff, never terminal */
    return true;
}

/* tests for each */
