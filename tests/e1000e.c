#include "e1000e.h"
#include <stdio.h>

/* simulated register file */
struct sim {
    uint32_t ctrl, status, eerd, ral, rah, icr, imc;
    uint16_t eeprom[3];
    int never_reset, never_done, link;
    uint32_t imc_writes;
};
static uint32_t rd(void *c, uint32_t r) {
    struct sim *s = c;
    switch (r) {
    case E1000E_CTRL: return s->ctrl;
    case E1000E_STATUS: return (s->ctrl & E1000E_CTRL_SLU) && s->link ? s->status | E1000E_STATUS_LU : s->status;
    case E1000E_EERD: return s->eerd;
    case E1000E_RAL0: return s->ral;
    case E1000E_RAH0: return s->rah;
    case E1000E_ICR: { uint32_t v = s->icr; s->icr = 0; return v; }
    default: return 0;
    }
}
static void wr(void *c, uint32_t r, uint32_t v) {
    struct sim *s = c;
    if (r == E1000E_CTRL) {
        if ((v & E1000E_CTRL_RST) && !s->never_reset) v &= ~E1000E_CTRL_RST; /* self-clearing */
        s->ctrl = v;
    } else if (r == E1000E_IMC) { s->imc = v; s->imc_writes++; }
    else if (r == E1000E_EERD && (v & E1000E_EERD_START) && !s->never_done) {
        unsigned a = (v >> 2) & 0xFF;
        s->eerd = ((uint32_t)(a < 3 ? s->eeprom[a] : 0) << 16) | E1000E_EERD_DONE;
    }
}
static const struct e1000e_regs_ops OPS = { rd, wr };

static int fails;
#define CHECK(x) do { if (!(x)) { printf("FAIL line %d: %s\n", __LINE__, #x); fails++; } } while (0)

int main(void) {
    uint8_t mac[6];
    uint64_t base = 0;

    CHECK(e1000e_pci_match(0x8086, 0x10D3) == 1);
    CHECK(e1000e_pci_match(0x8086, 0x15B8) == 1);
    CHECK(e1000e_pci_match(0x8086, 0x1234) == 0);
    CHECK(e1000e_pci_match(0x10EC, 0x10D3) == 0);

    CHECK(e1000e_bar_decode(0xFEB80000u, 0, &base) == E1000E_OK && base == 0xFEB80000ull);
    CHECK(e1000e_bar_decode(0xFEB8000Cu, 0, &base) == E1000E_OK && base == 0xFEB80000ull);
    CHECK(e1000e_bar_decode(0xFEB80004u, 0x2, &base) == E1000E_OK && base == 0x2FEB80000ull);
    CHECK(e1000e_bar_decode(0xC001u, 0, &base) == E1000E_ERR_NOT_MEM_BAR);
    CHECK(e1000e_bar_decode(0x0u, 0, &base) == E1000E_ERR_NOT_MEM_BAR);

    { /* MAC from RAL/RAH */
        struct sim s = { .ral = 0x12005452u, .rah = E1000E_RAH_AV | 0x5634u };
        CHECK(e1000e_read_mac(&OPS, &s, mac) == E1000E_OK);
        CHECK(mac[0] == 0x52 && mac[1] == 0x54 && mac[2] == 0x00 && mac[3] == 0x12 && mac[4] == 0x34 && mac[5] == 0x56);
    }
    { /* RAH not valid: EEPROM fallback */
        struct sim s = { .eeprom = { 0x5452, 0x1200, 0x5634 } };
        CHECK(e1000e_read_mac(&OPS, &s, mac) == E1000E_OK);
        CHECK(mac[0] == 0x52 && mac[1] == 0x54 && mac[2] == 0x00 && mac[3] == 0x12 && mac[4] == 0x34 && mac[5] == 0x56);
    }
    { /* multicast in RAL is rejected, EEPROM used */
        struct sim s = { .ral = 0x12005453u, .rah = E1000E_RAH_AV | 0x5634u, .eeprom = { 0x0A02, 0x0B0C, 0x0D0E } };
        CHECK(e1000e_read_mac(&OPS, &s, mac) == E1000E_OK && mac[0] == 0x02 && mac[5] == 0x0D);
    }
    { /* nothing valid anywhere */
        struct sim s = { .eeprom = { 0xFFFF, 0xFFFF, 0xFFFF } };
        CHECK(e1000e_read_mac(&OPS, &s, mac) == E1000E_ERR_NO_MAC);
    }
    { /* EEPROM never completes */
        struct sim s = { .never_done = 1 };
        CHECK(e1000e_read_mac(&OPS, &s, mac) == E1000E_ERR_EEPROM_TIMEOUT);
    }

    { /* reset */
        struct sim s = { .icr = 0x80 };
        CHECK(e1000e_reset(&OPS, &s) == E1000E_OK);
        CHECK(s.imc == 0xFFFFFFFFu && s.imc_writes == 2 && s.icr == 0);
        struct sim t = { .never_reset = 1 };
        CHECK(e1000e_reset(&OPS, &t) == E1000E_ERR_RESET_TIMEOUT);
    }

    { /* link */
        struct sim s = { .ctrl = E1000E_CTRL_LRST | E1000E_CTRL_PHY_RST | E1000E_CTRL_ILOS, .link = 1 };
        CHECK(e1000e_link_init(&OPS, &s) == E1000E_OK);
        CHECK((s.ctrl & (E1000E_CTRL_SLU | E1000E_CTRL_ASDE)) == (E1000E_CTRL_SLU | E1000E_CTRL_ASDE));
        CHECK((s.ctrl & (E1000E_CTRL_LRST | E1000E_CTRL_PHY_RST | E1000E_CTRL_ILOS)) == 0);
        struct sim d = { .link = 0 };
        CHECK(e1000e_link_init(&OPS, &d) == E1000E_ERR_NO_LINK);
    }

    if (fails) return 1;
    printf("e1000e: ok\n");
    return 0;
}
