struct virtio_dev { int bar; };
static inline int pci_msix_enable(void) { return 0; }
static inline int virtio_blk_attach(struct virtio_dev *d) { return 0; }
static inline int virtio_net_attach(struct virtio_dev *d) { return 0; }
int virtio_pci_msix_setup(struct virtio_dev *d);
int virtio_rebind_blk_net(struct virtio_dev *d);
