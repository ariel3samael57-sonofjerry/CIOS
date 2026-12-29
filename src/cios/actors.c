typedef struct {
    void (*recv)(void *);
} actor_t;

static void actor_dispatch(actor_t *a, void *m) {
    if (a && a->recv) a->recv(m);
}

void cios_async_actor_run(actor_t *a, void *msg) {
    actor_dispatch(a, msg);
}
