/*
 * Recon network-lab scanner skeleton
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#define MAX_SCANS 100

typedef struct {
    char ip[16];
    int port;
} ScanResult;

void scan_network(const char* network) {
    printf("Scanning network: %s\n", network);
    // Placeholder for actual scanning logic
}

int main(int argc, char* argv[]) {
    if (argc != 2) {
        fprintf(stderr, "Usage: %s <network>\n", argv[0]);
        return EXIT_FAILURE;
    }

    const char* network = argv[1];
    scan_network(network);

    return EXIT_SUCCESS;
}
