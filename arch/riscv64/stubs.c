#include <stdint.h>
const uint8_t user_guihello_elf[] = {0};
const uint32_t user_guihello_elf_len = 0;
const uint8_t user_compositor_elf[] = {0};
const uint32_t user_compositor_elf_len = 0;
const uint8_t user_uterm_elf[] = {0};
const uint32_t user_uterm_elf_len = 0;
const uint8_t user_files_elf[] = {0};
const uint32_t user_files_elf_len = 0;
const uint8_t evolve_demo_pkg[] = {0};
const uint32_t evolve_demo_pkg_len = 0;
const uint8_t user_hello_elf[] = {0};
const uint32_t user_hello_elf_len = 0;

void evolve_init(void) {}
void evolve_report(void) {}
int evolve_apply_path(const char *p) { (void)p; return -1; }
int evolve_commit(void) { return -1; }
int evolve_rollback(void) { return -1; }
int evolve_stage(const void *a, uint32_t b) { (void)a;(void)b; return -1; }
int evolve_verify(const void *a, uint32_t b) { (void)a;(void)b; return -1; }
int evolve_fetch_auto(void) { return -1; }
int evolve_udp_fetch(uint32_t a, uint16_t b, void *c, uint32_t d) {
    (void)a;(void)b;(void)c;(void)d; return -1;
}
int proc_exec(const char *path) { (void)path; return -1; }
int elf_exec(const char *path) { (void)path; return -1; }
int virtio_blk_pci_init(void) { return -1; }
void *virtio_blk_pci_dev;
int tftp_get(uint32_t a, const char *b, void *c, uint32_t d) {
    (void)a;(void)b;(void)c;(void)d; return -1;
}
