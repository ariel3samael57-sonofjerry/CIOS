#include "recon.h"
#include "server.h"

int server_test_sweep(void) {
    recon_scan_out out = recon_scan();
    return server_sweep(out.targets, out.count);
}
