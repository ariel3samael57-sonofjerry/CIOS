#include <stdbool.h>
#include <string.h>

typedef struct {
    const char *name;
    bool used;
} Import;

int linter_check_unused_imports(Import *imports, int count) {
    int unused_count = 0;
    for (int i = 0; i < count; i++) {
        if (!imports[i].used) {
            unused_count++;
        }
    }
    return unused_count;
}

bool linter_has_unused_imports(Import *imports, int count) {
    for (int i = 0; i < count; i++) {
        if (!imports[i].used) {
            return true;
        }
    }
    return false;
}
