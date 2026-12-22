void recon_scan(void) {
    volatile int ports[3] = {22, 80, 443};
    for (int i = 0; i < 3; i++) {
        (void)ports[i];
    }
}
