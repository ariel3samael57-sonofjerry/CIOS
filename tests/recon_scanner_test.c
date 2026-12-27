#include <assert.h>
#include <string.h>

/* Forward declaration of the function under test.
 * The actual implementation resides in src/recon_scanner.c (or similar).
 */
int recon_scan_host(const char *host);

/* Simple unit test for recon_scan_host targeting a lab host.
 * Expected behavior: return 0 on success, non‑zero on failure.
 */
static void test_recon_scan_lab_host(void) {
    const char *lab_host = "lab.example.com";
    int ret = recon_scan_host(lab_host);
    assert(ret == 0);
}

int main(void) {
    test_recon_scan_lab_host();
    return 0;
}
