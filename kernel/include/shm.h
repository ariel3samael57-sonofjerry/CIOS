#pragma once
#include <stdint.h>

#define SHM_MAX   8
#define SHM_NAME  16
#define SHM_BYTES 4096

struct shm_region {
    int used;
    char name[SHM_NAME];
    int owner_pid;
    int client_id; /* for compositor damage association */
    uint32_t w, h; /* logical size */
    uint8_t data[SHM_BYTES];
};

void shm_init(void);
int  shm_create(const char *name, uint32_t w, uint32_t h); /* id or -1 */
int  shm_attach(const char *name); /* id */
int  shm_write(int id, uint32_t off, const void *buf, uint32_t len);
int  shm_read(int id, uint32_t off, void *buf, uint32_t len);
uint8_t *shm_ptr(int id);
int  shm_destroy(int id);
void shm_report(void);
/* Blit region into FB at (x,y) — compositor helper */
int  shm_blit(int id, int x, int y);
