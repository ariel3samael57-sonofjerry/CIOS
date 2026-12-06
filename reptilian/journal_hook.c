/* configurable journal hook example */
static void (*jhook)(void*) = 0;
void set_journal_hook(void (*h)(void*)) { jhook = h; }
void call_journal_hook(void *cfg) { if (jhook) jhook(cfg); }
