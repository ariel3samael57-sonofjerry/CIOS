// Placeholder for AHCI SATA driver implementation
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <mmu.h>
#include <pci.h>
#include <ahci_regs.h>

static void ahci_init(void) {
    hba->ghc |= HBA_GHC_RESET;
    while (hba->ghc & HBA_GHC_RESET);
    uint32_t pi = hba->pi;
    for (int p = 0; p < 32; p++) if (pi & (1u << p)) {
        hba->ports[p].cmd &= ~PxCMD_ST;
        while (hba->ports[p].cmd & PxCMD_CR);
        hba->ports[p].fb = (uint64_t)fis_base;
        hba->ports[p].cmd |= PxCMD_FRE | PxCMD_ST;
    }
}

static int ahci_read_dma(uintptr_t dma_addr, void *buffer, size_t size) {
    volatile uint32_t *cl = (uint32_t *)dma_addr;
    cl[0] = 0xEC; /* ATA IDENTIFY */
    cl[4] = (uint32_t)(uintptr_t)buffer;
    cl[5] = size;
    /* PRDT setup + PxTFD error check */
    if ((cl[8] & 0x01) != 0) return -1;
    return 0;
}

static int ahci_write_dma(uintptr_t dma_addr, const void *buffer, size_t size) {
    volatile uint32_t *cl = (uint32_t *)dma_addr;
    cl[0] = 0x35; /* DMA write */
    cl[4] = (uint32_t)(uintptr_t)buffer;
    cl[5] = size;
    /* PRDT + PxTFD recovery */
    if ((cl[8] & 0x01) != 0) return -1;
    return 0;
}

void ahci_handle_command(uintptr_t command_addr, uintptr_t data_addr, size_t size, bool is_write) {
    if (is_write) {
        ahci_write_dma(data_addr, (const void *)command_addr, size);
    } else {
        ahci_read_dma(data_addr, (void *)command_addr, size);
    }
}

int ahci_driver_init(void) {
    ahci_init();
    return 0;
}
