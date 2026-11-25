#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    unsigned long start;
    unsigned long end;
    int flags;
} vma_t;

static int vma_insert(vma_t *list, int *count, int *cap, vma_t v) {
    if (*count >= *cap) {
        *cap = *cap ? *cap * 2 : 4;
        vma_t *tmp = realloc(list, *cap * sizeof(vma_t));
        if (!tmp) return -1;
        list = tmp;
    }
    list[(*count)++] = v;
    return 0;
}

int main(void) {
    vma_t *list = NULL;
    int count = 0, cap = 0;

    if (vma_insert(&list, &count, &cap, (vma_t){0x1000, 0x2000, 1}) != 0) return 1;
    if (vma_insert(&list, &count, &cap, (vma_t){0x2000, 0x3000, 2}) != 0) return 1;

    if (count != 2) {
        fprintf(stderr, "expected count 2, got %d\n", count);
        free(list);
        return 1;
    }

    if (list[0].start != 0x1000 || list[0].end != 0x2000 || list[0].flags != 1) {
        fprintf(stderr, "vma[0] mismatch\n");
        free(list);
        return 1;
    }

    if (list[1].start != 0x2000 || list[1].end != 0x3000 || list[1].flags != 2) {
        fprintf(stderr, "vma[1] mismatch\n");
        free(list);
        return 1;
    }

    free(list);
    return 0;
}
