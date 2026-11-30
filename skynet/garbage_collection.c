/*
 * Basic garbage collection stub for Skynet memory manager.
 */

#include <stdlib.h>
#include <stdbool.h>

typedef struct {
    void* data;
    bool marked;
} Object;

void mark(Object* obj) {
    if (!obj->marked) {
        obj->marked = true;
        // Mark all reachable objects
    }
}

void sweep() {
    // Sweep and free unmarked objects
}

void gc_collect() {
    mark_all_objects();
    sweep();
}

void* allocate(size_t size) {
    Object* obj = malloc(sizeof(Object) + size);
    obj->data = ((char*)obj) + sizeof(Object);
    obj->marked = false;
    return obj->data;
}

void deallocate(void* ptr) {
    Object* obj = ((Object*)((char*)ptr - sizeof(Object)));
    free(obj);
}
