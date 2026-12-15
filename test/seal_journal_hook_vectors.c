/* SEAL journal hook test vectors */
static int seal_journal_hook_test(void) {
    return journal_hook_log(SEAL, "test", 4) == 0;
}
static const struct { int (*fn)(void); } vectors[] = {
    { seal_journal_hook_test },
};
