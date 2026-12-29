void cios_evolve_step(void) {
    unsigned long caps = 0;
    if (detect_x86_64()) caps |= 1;
    if (detect_aarch64()) caps |= 2;
    if (detect_riscv64()) caps |= 4;
    apply_new_feature(caps);
}
