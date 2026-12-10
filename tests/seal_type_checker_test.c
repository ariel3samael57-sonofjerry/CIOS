void seal_type_check_basic(void) {
    int ok = 1;
    if (!ok) { /* fail */ }
}

int main(void) {
    seal_type_check_basic();
    return 0;
}
