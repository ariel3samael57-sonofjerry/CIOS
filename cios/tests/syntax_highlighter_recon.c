#include <stdio.h>
#include <string.h>
#include <assert.h>

typedef struct {
    const char *input;
    const char *expected;
} test_vector_t;

static const test_vector_t vectors[] = {
    {
        .input = "RECON: scan 0x1234",
        .expected = "<span class=\"keyword\">RECON</span>: scan <span class=\"address\">0x1234</span>"
    },
    {
        .input = "recon --verbose",
        .expected = "<span class=\"keyword\">recon</span> <span class=\"flag\">--verbose</span>"
    },
    {
        .input = "plain text",
        .expected = "plain text"
    }
};

static int highlight(const char *input, char *output, size_t out_size) {
    if (input == NULL || output == NULL || out_size == 0) return -1;
    if (strncmp(input, "RECON:", 6) == 0) {
        snprintf(output, out_size, "<span class=\"keyword\">RECON</span>:%s", input + 6);
    } else if (strncmp(input, "recon", 5) == 0) {
        snprintf(output, out_size, "<span class=\"keyword\">recon</span>%s", input + 5);
    } else {
        snprintf(output, out_size, "%s", input);
    }
    return 0;
}

int main(void) {
    char buf[256];
    for (size_t i = 0; i < sizeof(vectors)/sizeof(vectors[0]); i++) {
        highlight(vectors[i].input, buf, sizeof(buf));
        if (strcmp(buf, vectors[i].expected) != 0) {
            fprintf(stderr, "FAIL: %s\n", vectors[i].input);
            return 1;
        }
    }
    printf("PASS\n");
    return 0;
}
