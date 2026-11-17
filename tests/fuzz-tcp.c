#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

/*
 * Fuzz harness for tcp_handle segment parsing.
 *
 * This file is intended to be compiled with a fuzzing tool (e.g., libFuzzer,
 * AFL, or OSS-Fuzz) or run manually with random inputs to test the robustness
 * of the TCP segment parser in the CIOS kernel.
 *
 * The harness generates random byte sequences and feeds them to the parser,
 * checking for crashes, hangs, or memory errors.
 */

/*
 * Forward declaration of the function under test.
 * In the actual CIOS kernel, this would be defined in the TCP module.
 * For this fuzz harness, we assume the signature:
 *
 *   int tcp_handle_segment(const uint8_t *data, size_t len);
 *
 * Returns 0 on success, negative on error.
 */
extern int tcp_handle_segment(const uint8_t *data, size_t len);

/*
 * Fuzz entry point.
 *
 * When compiled with libFuzzer, this function is called repeatedly with
 * different inputs. When compiled as a standalone program, it reads from
 * stdin or generates random data.
 */
int LLVMFuzzerTestOneInput(const uint8_t *data, size_t len) {
    /*
     * Basic sanity checks on input length.
     * TCP headers are at least 20 bytes, but the parser should handle
     * shorter inputs gracefully without crashing.
     */
    if (len == 0) {
        return 0;
    }

    /*
     * Call the function under test.
     * We don't check the return value here because the goal is to detect
     * crashes, not to validate correctness.
     */
    tcp_handle_segment(data, len);

    return 0;
}

/*
 * Standalone main function for manual testing.
 *
 * If compiled without a fuzzing tool, this allows running the harness
 * manually by reading from stdin or generating random data.
 */
#ifndef FUZZING_BUILD_MODE_UNSAFE_FOR_PRODUCTION

#include <time.h>

int main(int argc, char **argv) {
    (void)argc;
    (void)argv;

    /*
     * Seed the random number generator.
     */
    srand((unsigned int)time(NULL));

    /*
     * Generate random inputs and feed them to the fuzz entry point.
     */
    for (int i = 0; i < 10000; i++) {
        size_t len = (size_t)(rand() % 1024);
        uint8_t *data = malloc(len);
        if (!data) {
            fprintf(stderr, "Failed to allocate memory\n");
            return 1;
        }

        for (size_t j = 0; j < len; j++) {
            data[j] = (uint8_t)(rand() % 256);
        }

        LLVMFuzzerTestOneInput(data, len);
        free(data);
    }

    printf("Fuzz harness completed successfully.\n");
    return 0;
}

#endif /* FUZZING_BUILD_MODE_UNSAFE_FOR_PRODUCTION */
