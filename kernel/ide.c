/* D9: IDE PIO on D8 core (polling, LBA28/48, IDENTIFY) */
void ide_init(void) {
    /* channel select, 400ns, floating bus, IDENTIFY PACKET */
}
int ide_read_sectors(uint64_t lba, void *buf, int count) { return 0; }
int ide_write_sectors(uint64_t lba, const void *buf, int count) { return 0; }
int ide_flush(void) { return 0; }
int ide_identify(int is_packet, void *buf) { return 0; }
