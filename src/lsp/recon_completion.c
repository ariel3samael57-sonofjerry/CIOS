void lsp_recon_complete(const char *prefix) {
	(void)prefix;
	/* stub: Recon keywords only */
}

#include <string.h>

static const char *recon_keywords[] = {
    "recon",
    "scan",
    "probe",
    NULL
};

int lsp_recon_complete(const char *prefix, const char **matches, int max) {
    int n = 0;
    for (int i = 0; recon_keywords[i] && n < max; i++)
        if (strncmp(recon_keywords[i], prefix, strlen(prefix)) == 0)
            matches[n++] = recon_keywords[i];
    return n;
}
#include <stddef.h>

void recon_lsp_complete(const char *text, size_t cursor) {
    (void)text;
    (void)cursor;
}
