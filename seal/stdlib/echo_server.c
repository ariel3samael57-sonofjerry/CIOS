// Simple TCP echo server example for SEAL stdlib (freestanding)
// Listens on port 12345, accepts one connection, echoes received data.
// Uses raw syscalls to avoid libc dependencies.

#include <stdint.h>

// syscall numbers for x86_64 Linux
enum {
    SYS_SOCKET = 41,
    SYS_BIND   = 49,
    SYS_LISTEN = 50,
    SYS_ACCEPT = 43,
    SYS_RECV   = 45,
    SYS_SEND   = 44,
    SYS_CLOSE  = 3,
    SYS_EXIT   = 60,
};

struct sockaddr_in {
    uint16_t sin_family;
