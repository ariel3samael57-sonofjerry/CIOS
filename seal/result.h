#ifndef SEAL_RESULT_H
#define SEAL_RESULT_H

typedef enum {
    SEAL_OK = 0,
    SEAL_ERR_GENERIC = 1,
    SEAL_ERR_INVALID = 2,
} seal_result;

static inline int seal_is_ok(seal_result r) { return r == SEAL_OK; }

#endif
