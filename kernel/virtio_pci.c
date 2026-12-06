void virtio_pci_msix_setup(struct virtio_dev *dev, int qnum) {
    pci_msix_enable(dev->pci, qnum + 2);
    for (int i = 0; i < qnum; i++)
        dev->queues[i].vector = i + 2;
}

void virtio_rebind_blk_net(struct virtio_dev *dev) {
    if (dev->type == VIRTIO_BLK)
        virtio_blk_attach(dev);
    else if (dev->type == VIRTIO_NET)
        virtio_net_attach(dev);
}
