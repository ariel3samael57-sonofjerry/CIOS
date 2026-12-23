#include <stdio.h>
#include <string.h>
#include "recon_scanner.h"

static int test_scan_lab_network(void) {
    recon_config_t cfg;
    memset(&cfg, 0, sizeof(cfg));
    cfg.network = "lab";
    cfg.timeout_ms = 100;

    recon_result_t res;
    memset(&res, 0, sizeof(res));

    int rc = recon_scan(&cfg, &res);
    if (rc != 0) {
        fprintf(stderr, "FAIL: recon_scan returned %d\n", rc);
        return 1;
    }

    if (res.node_count < 1) {
        fprintf(stderr, "FAIL: expected at least 1 node in lab network, got %d\n", res.node_count);
        return 1;
    }

    if (res.nodes[0].status != RECON_STATUS_UP) {
        fprintf(stderr, "FAIL: expected first node status UP, got %d\n", res.nodes[0].status);
        return 1;
    }

    if (strcmp(res.nodes[0].id, "lab-node-0") != 0) {
        fprintf(stderr, "FAIL: expected node id 'lab-node-0', got '%s'\n", res.nodes[0].id);
        return 1;
    }

    printf("PASS: recon_scanner_integration\n");
    return 0;
}

int main(void) {
    int failures = 0;
    failures += test_scan_lab_network();
    if (failures > 0) {
        fprintf(stderr, "FAILED: %d test(s)\n", failures);
        return 1;
    }
    return 0;
}
