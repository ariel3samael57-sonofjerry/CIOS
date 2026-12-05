#include <stdint.h>

typedef struct {
    uint64_t start;
    uint64_t end;
} Window;

int walk_forward_compare(Window *anchored, Window *rolling, int n) {
    int matches = 0;
    for (int i = 0; i < n; i++) {
        if (anchored[i].start == rolling[i].start &&
            anchored[i].end == rolling[i].end) {
            matches++;
        }
    }
    return matches;
}
