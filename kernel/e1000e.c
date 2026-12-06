static struct e1000e_rx_desc rx_ring[RX_RING_SIZE] __attribute__((aligned(16)));
static struct e1000e_tx_desc tx_ring[TX_RING_SIZE] __attribute__((aligned(16)));

void e1000e_init_rings(void) {
    for (int i = 0; i < RX_RING_SIZE; i++) {
        rx_ring[i].buffer_addr = (uint64_t)alloc_page();
        rx_ring[i].status = 0;
    }
    for (int i = 0; i < TX_RING_SIZE; i++) {
        tx_ring[i].buffer_addr = 0;
        tx_ring[i].cmd = 0;
    }
    writel(RDBAL, (uint32_t)(uintptr_t)rx_ring);
    writel(TDBAL, (uint32_t)(uintptr_t)tx_ring);
}

int e1000e_send(const void *pkt, size_t len) {
    int tail = readl(TDT);
    tx_ring[tail].buffer_addr = (uint64_t)pkt;
    tx_ring[tail].length = len;
    tx_ring[tail].cmd = E1000_TXD_CMD_EOP | E1000_TXD_CMD_RS;
    writel(TDT, (tail + 1) % TX_RING_SIZE);
    return 0;
}

int e1000e_recv(void *buf, size_t *len) {
    int head = readl(RDH);
    if (!(rx_ring[head].status & E1000_RXD_STAT_DD)) return -1;
    *len = rx_ring[head].length;
    memcpy(buf, (void*)(uintptr_t)rx_ring[head].buffer_addr, *len);
    rx_ring[head].status = 0;
    writel(RDT, (head + 1) % RX_RING_SIZE);
    return 0;
}

int e1000e_link_status(void) {
    return (readl(STATUS) & E1000_STATUS_LU) != 0;
}
