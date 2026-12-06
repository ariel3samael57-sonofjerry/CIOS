#include "seal/manifest.h"
#include "recon/test.h"

static void test_parse_minimal(void) {
    const char *m = "name: foo\nversion: 0.1\n";
    seal_manifest_t mf;
    recon_assert(seal_manifest_parse(&mf, m, strlen(m)) == 0);
    recon_assert(strcmp(mf.name, "foo") == 0);
}

RECON_TEST_REGISTER(test_parse_minimal);
