#pragma once
#include <stdint.h>

#define TFTP_PORT        69
#define TFTP_BLOCK_SIZE  512
#define TFTP_OP_RRQ      1
#define TFTP_OP_WRQ      2
#define TFTP_OP_DATA     3
#define TFTP_OP_ACK      4
#define TFTP_OP_ERROR    5

/* Fetch file via TFTP RRQ into buf. Returns byte count or -1.
 * src_ip: server IPv4 host order (e.g. 0x0A000202 = 10.0.2.2 QEMU host)
 */
int tftp_get(uint32_t src_ip, const char *filename, void *buf, uint32_t max);
