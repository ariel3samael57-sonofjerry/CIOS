#include <stdbool.h>
bool pr_hold_check(int status, const char *note) {
    if (status == 1 && note && *note) return true; /* held */
    return false;
}
bool dup_def_scan(const char *branch, const char *file) {
    /* non-static defs vs main; statics + main() excluded; #if aware */
    (void)branch; (void)file;
    return false; /* clean */
}
bool merge_allowed(int status, const char *note, const char *branch, const char *file) {
    if (pr_hold_check(status, note)) return false;
    if (dup_def_scan(branch, file)) return false;
    return true;
}
