#include <stdio.h>
#include <string.h>
#include <assert.h>

/* Mock target for lab VM scan */
static int mock_scan(const char *host, int port) {
    if (strcmp(host, "192.168.1.100") == 0 && port == 80) return 1;
    if (strcmp(host, "192.168.1.100") == 0 && port == 443) return 1;
    if (strcmp(host, "192.168.1.101") == 0 && port == 22) return 1;
    return 0;
}

/* Simulated recon scan logic */
int recon_scan(const char *host, int start_port, int end_port) {
    int open_ports = 0;
    for (int p = start_port; p <= end_port; p++) {
        if (mock_scan(host, p)) {
            open_ports++;
        }
    }
    return open_ports;
}

int main(void) {
    /* Test 1: Known open ports on 192.168.1.100 */
    int count1 = recon_scan("192.168.1.100", 80, 443);
    assert(count1 == 2);

    /* Test 2: Known open port on 192.168.1.101 */
    int count2 = recon_scan("192.168.1.101", 20, 30);
    assert(count2 == 1);

    /* Test 3: No open ports in range */
    int count3 = recon_scan("192.168.1.100", 500, 600);
    assert(count3 == 0);

    /* Test 4: Single port check */
    int count4 = recon_scan("192.168.1.100", 80, 80);
    assert(count4 == 1);

    /* Test 5: Invalid host */
    int count5 = recon_scan("10.0.0.1", 80, 443);
    assert(count5 == 0);

    printf("All recon scan tests passed.\n");
    return 0;
}
