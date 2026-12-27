#include <stdio.h>
#include <string.h>

typedef struct {
    char key[64];
    char value[256];
} MemoryEntry;

static MemoryEntry store[16];
static int count = 0;

int memory_set(const char *key, const char *value) {
    if (count >= 16) return -1;
    strncpy(store[count].key, key, 63);
    store[count].key[63] = '\0';
    strncpy(store[count].value, value, 255);
    store[count].value[255] = '\0';
    count++;
    return 0;
}

const char *memory_get(const char *key) {
    for (int i = 0; i < count; i++) {
        if (strcmp(store[i].key, key) == 0) {
            return store[i].value;
        }
    }
    return NULL;
}

int main(void) {
    memory_set("pilot", "active");
    const char *val = memory_get("pilot");
    if (val && strcmp(val, "active") == 0) {
        printf("OK\n");
        return 0;
    }
    printf("FAIL\n");
    return 1;
}
