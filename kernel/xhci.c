static void xhci_controller_init(uint64_t bar0) {
    volatile uint32_t *cap = (volatile uint32_t *)bar0;
    uint32_t hcc = cap[0x01];
    uint32_t ctxsz = (hcc & (1u << 2)) ? 64 : 32;
    uint64_t dcbaa = (uint64_t)kmalloc(256 * 8);
    cap[0x30] = (uint32_t)dcbaa;
    cap[0x31] = (uint32_t)(dcbaa >> 32);
    uint64_t cmd_ring = (uint64_t)kmalloc(4096);
    cap[0x20] = (uint32_t)cmd_ring | 1;
    uint64_t evt_ring = (uint64_t)kmalloc(4096);
    cap[0x18] = (uint32_t)evt_ring;
    cap[0x00] |= 1u; /* Run/Stop */
}
