/* Unit tests for Kraken session filter logic */
#include <assert.h>
#include "kraken_session.h"

/* Helper to create a session */
static struct kraken_session make_session(int id, const char *status) {
    struct kraken_session s;
    s.id = id;
    s.status = status;
    return s;
}

int main(void) {
    /* Test that sessions with id <= 0 are filtered out */
    struct kraken_session s1 = make_session(0, "active");
    assert(!kraken_session_filter(&s1));

    struct kraken_session s2 = make_session(-5, "inactive");
    assert(!kraken_session_filter(&s2));

    /* Test that sessions with positive id pass the filter */
    struct kraken_session s3 = make_session(42, "active");
    assert(kraken_session_filter(&s3));

    /* Test that NULL pointer is safely rejected */
    assert(!kraken_session_filter(NULL));

    return 0;
}
/* End of kraken_session_filter_test.c */
