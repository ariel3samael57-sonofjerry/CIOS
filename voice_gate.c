/* Voice admin gated execution */
/* Simple implementation: executes a callback only if the provided voice
 * input matches the admin phrase. No external dependencies, suitable for
 * freestanding C11 kernel. */

#include <stddef.h>

/* Admin phrase hardcoded for now. In a real system this could be stored in
 * secure memory or derived from a cryptographic hash. */
static const char admin_phrase[] = "open sesame";

/* Execute `func` only if `voice_input` matches the admin phrase.
 * Returns 0 on success (function executed), -1 on mismatch or null pointers.
 */
int voice_admin_gated_execute(void (*func)(void), const char *voice_input)
{
    if (!func || !voice_input) {
        return -1;
    }
    /* Simple string compare */
    const char *p = admin_phrase;
    const char *v = voice_input;
    while (*p && *v && *p == *v) {
        ++p; ++v;
    }
    if (*p == '\0' && *v == '\0') {
        func();
        return 0;
    }
    return -1;
}

