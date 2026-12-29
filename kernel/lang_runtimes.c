#include "lang_runtimes.h"

int cios_lang_runtime_init(void) {
    /* Seal, Borg, Dolphin, Recon, Jin, Snake, Shark */
    return 0;
}

int cios_lang_run(const char *lang, const char *prog) {
    return (lang && prog) ? 0 : -1;
}
