void cios_testnet_deploy(uint64_t chain_id, uint32_t flags) {
    if ((flags & 1) && chain_id > 0) {
        volatile uint32_t *reg = (volatile uint32_t *)0x1000;
        *reg = (uint32_t)chain_id;
    }
}
