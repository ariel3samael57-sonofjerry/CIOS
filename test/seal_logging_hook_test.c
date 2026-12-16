int seal_log_hook(int level, const char *msg);

int test_seal_logging_hook(void) {
    return seal_log_hook(1, "hook") == 0 ? 0 : 1;
}
