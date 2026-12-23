#include <stdio.h>
#include <stdint.h>
#include <assert.h>

typedef struct {
    uint64_t capacity;
    uint64_t used;
} Engres;

int engres_init(Engres *e, uint64_t cap) {
    if (!e) return -1;
    e->capacity = cap;
    e->used = 0;
    return 0;
}

int engres_alloc(Engres *e, uint64_t amount) {
    if (!e || amount > e->capacity - e->used) return -1;
    e->used += amount;
    return 0;
}

int engres_free(Engres *e, uint64_t amount) {
    if (!e || amount > e->used) return -1;
    e->used -= amount;
    return 0;
}

int main(void) {
    Engres e;
    assert(engres_init(&e, 100) == 0);
    assert(e.used == 0);
    assert(e.capacity == 100);
    
    assert(engres_alloc(&e, 50) == 0);
    assert(e.used == 50);
    
    assert(engres_alloc(&e, 60) == -1);
    assert(e.used == 50);
    
    assert(engres_free(&e, 20) == 0);
    assert(e.used == 30);
    
    assert(engres_free(&e, 40) == -1);
    assert(e.used == 30);
    
    assert(engres_alloc(&e, 70) == 0);
    assert(e.used == 100);
    
    return 0;
}
