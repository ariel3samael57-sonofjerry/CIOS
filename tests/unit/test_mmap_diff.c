/* Freestanding unit test: memory-map diff reporter */

typedef unsigned long size_t;
typedef unsigned long uintptr_t;

#define MMAP_MAX_ENTRIES 8
#define MMAP_DIFF_MODIFIED 1
#define MMAP_DIFF_ADDED    2
#define MMAP_DIFF_REMOVED  3

struct mmap_entry {
    uintptr_t base;
    size_t size;
    unsigned int flags;
};

struct mmap_diff {
    uintptr_t base;
    int kind;
};

static int mmap_diff_report(const struct mmap_entry *old_map, size_t old_len,
                           const struct mmap_entry *new_map, size_t new_len,
                           struct mmap_diff *out, size_t max_out)
{
    size_t out_idx = 0;

    for (size_t i = 0; i < old_len; i++) {
        int found = 0;
        for (size_t j = 0; j < new_len; j++) {
            if (old_map[i].base == new_map[j].base) {
                found = 1;
                if ((old_map[i].size != new_map[j].size ||
                     old_map[i].flags != new_map[j].flags) && out_idx < max_out) {
                    out[out_idx].base = old_map[i].base;
                    out[out_idx++].kind = MMAP_DIFF_MODIFIED;
                }
                break;
            }
        }
        if (!found && out_idx < max_out) {
            out[out_idx].base = old_map[i].base;
            out[out_idx++].kind = MMAP_DIFF_REMOVED;
        }
    }

    for (size_t j = 0; j < new_len; j++) {
        int found = 0;
        for (size_t i = 0; i < old_len; i++) {
            if (new_map[j].base == old_map[i].base) {
                found = 1;
                break;
            }
        }
        if (!found && out_idx < max_out) {
            out[out_idx].base = new_map[j].base;
            out[out_idx++].kind = MMAP_DIFF_ADDED;
        }
    }
    return (int)out_idx;
}

int main(void)
{
    const struct mmap_entry a[2] = { {0x1000, 0x1000, 1}, {0x2000, 0x2000, 0} };
    const struct mmap_entry b[2] = { {0x1000, 0x1000, 2}, {0x3000, 0x1000, 0} };
    struct mmap_diff diffs[4];
    int count = mmap_diff_report(a, 2, b, 2, diffs, 4);
    return (count == 3) ? 0 : 1;
}
