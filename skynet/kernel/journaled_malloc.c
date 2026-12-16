typedef unsigned long size_t;
static char journal[4096];
static size_t jpos = 0;
void *journaled_malloc(size_t sz) {
    if (jpos + sz > sizeof(journal)) return 0;
    void *p = journal + jpos;
    jpos += sz;
    return p;
}
