#include <stddef.h>

struct recon_output {
    int status;
    const char *schema;
};

static struct recon_output recon_default = {0, "v1"};
