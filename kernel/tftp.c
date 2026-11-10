#include "include/tftp.h"
#include "include/udp.h"
#include "include/net.h"
#include "include/arch_hal.h"
#include <stdint.h>

#if defined(__x86_64__) || defined(__amd64__)
#include "include/kernel.h"
#define TW(s) console_write(s)
#define TD(v) console_write_dec(v)
#else
#define TW(s) arch_write(s)
static void td(uint64_t v) {
    char b[24]; int i = 0;
    if (!v) { arch_write("0"); return; }
    while (v) { b[i++] = '0' + (v % 10); v /= 10; }
    while (i--) { char c[2] = { b[i], 0 }; arch_write(c); }
}
#define TD(v) td(v)
#endif

static uint16_t tftp_local_port = 41000;

static int str_len(const char *s) {
    int n = 0;
    while (s && s[n]) n++;
    return n;
}

static void delay_spin(int n) {
    for (volatile int i = 0; i < n; i++)
        ;
}

/* Build RRQ: op=1 | filename | 0 | "octet" | 0 */
static int build_rrq(uint8_t *out, int max, const char *filename) {
    int fl = str_len(filename);
    int need = 2 + fl + 1 + 5 + 1; /* octet */
    if (need > max) return -1;
    out[0] = 0;
    out[1] = TFTP_OP_RRQ;
    int o = 2;
    for (int i = 0; i < fl; i++)
        out[o++] = (uint8_t)filename[i];
    out[o++] = 0;
    const char *mode = "octet";
    for (int i = 0; mode[i]; i++)
        out[o++] = (uint8_t)mode[i];
    out[o++] = 0;
    return o;
}

static int send_ack(uint32_t server_ip, uint16_t server_port, uint16_t block) {
    uint8_t ack[4];
    ack[0] = 0;
    ack[1] = TFTP_OP_ACK;
    ack[2] = (block >> 8) & 0xff;
    ack[3] = block & 0xff;
    return udp_send(tftp_local_port, server_ip, server_port, ack, 4);
}

int tftp_get(uint32_t server_ip, const char *filename, void *buf, uint32_t max) {
    if (!net_present() || !filename || !buf || max < 64)
        return -1;

    tftp_local_port++;
    if (tftp_local_port < 41000)
        tftp_local_port = 41000;

    uint8_t rrq[128];
    int rrq_len = build_rrq(rrq, sizeof(rrq), filename);
    if (rrq_len < 0) {
        TW("tftp: filename too long\n");
        return -1;
    }

    TW("tftp: RRQ ");
    TW(filename);
    TW(" from ");
    TD((server_ip >> 24) & 0xff); TW(".");
    TD((server_ip >> 16) & 0xff); TW(".");
    TD((server_ip >> 8) & 0xff); TW(".");
    TD(server_ip & 0xff);
    TW("\n");

    if (udp_send(tftp_local_port, server_ip, TFTP_PORT, rrq, (uint32_t)rrq_len) < 0) {
        TW("tftp: RRQ send failed\n");
        return -1;
    }

    uint8_t *out = (uint8_t *)buf;
    uint32_t total = 0;
    uint16_t expect = 1;
    uint16_t data_port = 0; /* negotiated by first DATA */

    for (int tries = 0; tries < 30; tries++) {
        delay_spin(20000);
        uint8_t pkt[520];
        uint32_t src = 0;
        uint16_t sport = 0;
        int n = udp_recv(tftp_local_port, &src, &sport, pkt, sizeof(pkt));
        if (n < 4)
            continue;

        uint16_t op = ((uint16_t)pkt[0] << 8) | pkt[1];
        if (op == TFTP_OP_ERROR) {
            TW("tftp: server ERROR\n");
            return -1;
        }
        if (op != TFTP_OP_DATA)
            continue;

        uint16_t block = ((uint16_t)pkt[2] << 8) | pkt[3];
        if (!data_port)
            data_port = sport;

        if (block != expect) {
            /* re-ACK last accepted */
            if (expect > 1)
                send_ack(server_ip, data_port, (uint16_t)(expect - 1));
            continue;
        }

        int dlen = n - 4;
        if (dlen < 0) dlen = 0;
        if (total + (uint32_t)dlen > max) {
            TW("tftp: buffer full\n");
            send_ack(server_ip, data_port, block);
            return -1;
        }
        for (int i = 0; i < dlen; i++)
            out[total + (uint32_t)i] = pkt[4 + i];
        total += (uint32_t)dlen;

        send_ack(server_ip, data_port, block);
        expect++;

        if (dlen < TFTP_BLOCK_SIZE) {
            TW("tftp: got ");
            TD(total);
            TW(" bytes\n");
            return (int)total;
        }
    }

    TW("tftp: timeout\n");
    return -1;
}
