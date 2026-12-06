// This is a placeholder for the xHCI implementation.
static int xhci_port_reset(uint8_t port) { return (port < 16) ? 0 : -1; }
static int xhci_fetch_descriptor(void) { return 0; }
static int xhci_assign_address(void) { return 0; }
void xhci_poll_hid(void) { volatile uint32_t *r = (void*)0xfee00000; (void)*r; }
