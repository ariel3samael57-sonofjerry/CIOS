#include <stdint.h>
#include <stddef.h>
#include <string.h>

typedef enum {
    PORT_OK = 0,
    PORT_ERR_NULL,
    PORT_ERR_SIZE,
    PORT_ERR_ARCH,
    PORT_ERR_INSTR
} port_status_t;

typedef struct {
    uint8_t opcode;
    uint8_t flags;
    uint32_t immediate;
    uint32_t dst;
    uint32_t src;
} cios_instr_t;

typedef struct {
    const uint8_t *bin;
    size_t len;
    cios_instr_t *out;
    size_t out_cap;
    size_t out_len;
    port_status_t status;
} port_ctx_t;

static int is_x86_64(const uint8_t *bin, size_t len) {
    if (len < 4) return 0;
    return bin[0] == 0x7f && bin[1] == 'E' && bin[2] == 'L' && bin[3] == 'F';
}

static int is_arm64(const uint8_t *bin, size_t len) {
    if (len < 4) return 0;
    return bin[0] == 0x7f && bin[1] == 'E' && bin[2] == 'L' && bin[3] == 'F';
}

static port_status_t decode_x86_64(port_ctx_t *ctx, size_t offset) {
    if (offset + 1 > ctx->len) return PORT_ERR_SIZE;
    if (ctx->out_len >= ctx->out_cap) return PORT_ERR_SIZE;

    cios_instr_t instr = {0};
    instr.opcode = ctx->bin[offset];

    if (instr.opcode == 0x90) {
        instr.flags = 0x01;
    } else if (instr.opcode == 0xc3) {
        instr.flags = 0x02;
    } else if (instr.opcode == 0xb8) {
        if (offset + 5 > ctx->len) return PORT_ERR_SIZE;
        instr.flags = 0x04;
        instr.immediate = (uint32_t)ctx->bin[offset+1] |
                          ((uint32_t)ctx->bin[offset+2] << 8) |
                          ((uint32_t)ctx->bin[offset+3] << 16) |
                          ((uint32_t)ctx->bin[offset+4] << 24);
        instr.dst = 0;
    } else {
        return PORT_ERR_INSTR;
    }

    ctx->out[ctx->out_len++] = instr;
    return PORT_OK;
}

static port_status_t decode_arm64(port_ctx_t *ctx, size_t offset) {
    if (offset + 4 > ctx->len) return PORT_ERR_SIZE;
    if (ctx->out_len >= ctx->out_cap) return PORT_ERR_SIZE;

    uint32_t word = (uint32_t)ctx->bin[offset] |
                    ((uint32_t)ctx->bin[offset+1] << 8) |
                    ((uint32_t)ctx->bin[offset+2] << 16) |
                    ((uint32_t)ctx->bin[offset+3] << 24);

    cios_instr_t instr = {0};
    instr.opcode = (uint8_t)(word & 0xff);

    if (word == 0xd503201f) {
        instr.flags = 0x01;
    } else if (word == 0xd65f03c0) {
        instr.flags = 0x02;
    } else {
        return PORT_ERR_INSTR;
    }

    ctx->out[ctx->out_len++] = instr;
    return PORT_OK;
}

port_status_t cios_port_disassemble(const uint8_t *bin, size_t len, cios_instr_t *out, size_t out_cap) {
    if (!bin || !out || out_cap == 0) return PORT_ERR_NULL;
    if (len == 0) return PORT_ERR_SIZE;

    port_ctx_t ctx = {0};
    ctx.bin = bin;
    ctx.len = len;
    ctx.out = out;
    ctx.out_cap = out_cap;
    ctx.out_len = 0;
    ctx.status = PORT_OK;

    int arch = 0;
    if (is_x86_64(bin, len)) {
        arch = 1;
    } else if (is_arm64(bin, len)) {
        arch = 2;
    } else {
        return PORT_ERR_ARCH;
    }

    size_t offset = 0;
    while (offset < len) {
        port_status_t st;
        if (arch == 1) {
            st = decode_x86_64(&ctx, offset);
            if (st != PORT_OK) return st;
            offset += 1;
            if (ctx.out[ctx.out_len-1].flags == 0x04) offset += 4;
        } else {
            st = decode_arm64(&ctx, offset);
            if (st != PORT_OK) return st;
            offset += 4;
        }
    }

    return PORT_OK;
}

port_status_t cios_port_reassemble(const cios_instr_t *instrs, size_t count, uint8_t *out, size_t out_cap) {
    if (!instrs || !out || out_cap == 0) return PORT_ERR_NULL;
    if (count == 0) return PORT_ERR_SIZE;

    size_t offset = 0;
    for (size_t i = 0; i < count; i++) {
        const cios_instr_t *ins = &instrs[i];
        if (ins->flags == 0x01) {
            if (offset + 1 > out_cap) return PORT_ERR_SIZE;
            out[offset++] = 0x90;
        } else if (ins->flags == 0x02) {
            if (offset + 1 > out_cap) return PORT_ERR_SIZE;
            out[offset++] = 0xc3;
        } else if (ins->flags == 0x04) {
            if (offset + 5 > out_cap) return PORT_ERR_SIZE;
            out[offset++] = 0xb8;
            out[offset++] = (uint8_t)(ins->immediate & 0xff);
            out[offset++] = (uint8_t)((ins->immediate >> 8) & 0xff);
            out[offset++] = (uint8_t)((ins->immediate >> 16) & 0xff);
            out[offset++] = (uint8_t)((ins->immediate >> 24) & 0xff);
        } else {
            return PORT_ERR_INSTR;
        }
    }

    return PORT_OK;
}
