#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>
#include <time.h>

/* Forward declaration of the function under test */
extern int dhcp_parse(const uint8_t *data, size_t len, void *out);

/* Simple output structure to satisfy the void* parameter */
struct dhcp_output {
    uint8_t data[512];
    size_t len;
};

int main(int argc, char **argv) {
    (void)argc;
    (void)argv;

    struct dhcp_output out;
    memset(&out, 0, sizeof(out));

    /* Run for 60 seconds */
    time_t start = time(NULL);
    time_t end = start + 60;

    /* Generate deterministic pseudo-random data for fuzzing */
    uint8_t buf[1024];
    size_t buf_len = 0;
    uint32_t seed = 12345;

    while (time(NULL) < end) {
        /* Generate random length between 0 and 1024 */
        seed = seed * 1103515245 + 12345;
        buf_len = (seed >> 16) % 1025;

        /* Fill buffer with pseudo-random data */
        for (size_t i = 0; i < buf_len; i++) {
            seed = seed * 1103515245 + 12345;
            buf[i] = (seed >> 16) & 0xFF;
        }

        /* Call the function under test */
        int ret = dhcp_parse(buf, buf_len, &out);
        (void)ret; /* Ignore return value for now */

        /* Check for crashes or assertion failures */
        if (out.len > sizeof(out.data)) {
            fprintf(stderr, "Fuzz: output buffer overflow detected\n");
            return 1;
        }
    }

    fprintf(stderr, "Fuzz: completed 60s run without crashes\n");
    return 0;
}
