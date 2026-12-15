#include <assert.h>
#include <stddef.h>

struct event { int type; };
static struct event q[4];
static size_t head, tail;

static void push(int t) { q[tail++ % 4] = (struct event){t}; }
static int pop(void) { return q[head++ % 4].type; }

int main(void) {
    push(1); push(2);
    assert(pop() == 1);
    assert(pop() == 2);
    assert(head == 2 && tail == 2);
    return 0;
}
