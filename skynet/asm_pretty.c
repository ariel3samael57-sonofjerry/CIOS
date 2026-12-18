/* SPDX-License-Identifier: MIT */
/* Skynet assembler pretty-printer - freestanding C11 */

#include <stddef.h>
#include <stdint.h>

/* Local definitions to avoid external dependencies for this basic implementation */
typedef enum {
    SKYNET_OP_NONE = 0,
    SKYNET_OP_NOP,
    SKYNET_OP_RET,
    SKYNET_OP_REG,
    SKYNET_OP_IMM,
    SKYNET_OP_MEM
} skynet_op_t;

typedef struct {
    skynet_op_t type;
    union {
        uint64_t reg;
        uint64_t imm;
        struct {
            uint64_t base;
            uint64_t offset;
        } mem;
    };
} skynet_operand_t;

#define SKYNET_MAX_OPERANDS 4

typedef struct {
    skynet_op_t op;
    skynet_operand_t operands[SKYNET_MAX_OPERANDS];
} skynet_insn_t;

static const char *skynet_mnemonic_str(skynet_op_t op)
{
    switch (op) {
        case SKYNET_OP_NOP: return "nop";
        case SKYNET_OP_RET: return "ret";
        default: return "unknown";
    }
}

static void putc_u64(uint64_t v, char *buf, size_t *pos, size_t cap)
{
    char tmp[24];
    int len = 0;
    if (v == 0) {
        tmp[len++] = '0';
    } else {
        while (v && len < 24) {
            tmp[len++] = '0' + (v % 10);
            v /= 10;
        }
    }
    while (len-- && *pos + 1 < cap) {
        buf[(*pos)++] = tmp[len];
    }
}

size_t skynet_asm_pretty(const skynet_insn_t *insn, char *buf, size_t cap)
{
    size_t pos = 0;

    if (!insn || !buf || cap == 0) {
        return 0;
    }

    const char *mnemonic = skynet_mnemonic_str(insn->op);
    while (*mnemonic && pos + 1 < cap) {
        buf[pos++] = *mnemonic++;
    }

    if (insn->op != SKYNET_OP_NOP && insn->op != SKYNET_OP_RET) {
        if (pos + 1 < cap) buf[pos++] = ' ';

        for (int i = 0; i < SKYNET_MAX_OPERANDS; i++) {
            const skynet_operand_t *op = &insn->operands[i];
            if (op->type == SKYNET_OP_NONE) break;

            if (i > 0) {
                if (pos + 2 < cap) {
                    buf[pos++] = ',';
                    buf[pos++] = ' ';
                }
            }

            switch (op->type) {
            case SKYNET_OP_REG:
                if (pos + 3 < cap) {
                    buf[pos++] = 'r';
                    putc_u64(op->reg, buf, &pos, cap);
                }
                break;
            case SKYNET_OP_IMM:
                if (pos + 3 < cap) {
                    buf[pos++] = '#';
                    putc_u64(op->imm, buf, &pos, cap);
                }
                break;
            case SKYNET_OP_MEM:
                if (pos + 4 < cap) {
                    buf[pos++] = '[';
                    buf[pos++] = 'r';
                    putc_u64(op->mem.base, buf, &pos, cap);
                    if (op->mem.offset) {
                        if (pos + 2 < cap) {
                            buf[pos++] = '+';
                            putc_u64(op->mem.offset, buf, &pos, cap);
                        }
                    }
                    if (pos + 1 < cap) buf[pos++] = ']';
                }
                break;
            default:
                break;
            }
        }
    }

    if (pos < cap) buf[pos] = '\0';
    return pos;
}
