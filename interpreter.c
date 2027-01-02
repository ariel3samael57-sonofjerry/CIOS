/* Simple bytecode interpreter with CALL opcode */
/* Freestanding C11, no libc */

typedef unsigned char uint8_t;
typedef unsigned long size_t;

/* Opcode definitions */
enum {
    OP_NOP  = 0x00,
    OP_CALL = 0x01,
    OP_RET  = 0x02,
    OP_HALT = 0xFF
};

/* Maximum call stack depth */
#define CALL_STACK_MAX 256

/* Interpreter state */
struct interp {
    const uint8_t *code;
    size_t len;
    size_t pc;
    size_t stack[CALL_STACK_MAX];
    size_t sp;
};

static void interp_init(struct interp *i, const uint8_t *code, size_t len)
{
    i->code = code;
    i->len = len;
    i->pc = 0;
    i->sp = 0;
}

/* Execute bytecode */
void interpret(const uint8_t *code, size_t len)
{
    struct interp i;
    interp_init(&i, code, len);

    while (i.pc < i.len) {
        uint8_t op = i.code[i.pc];
        switch (op) {
        case OP_NOP:
            i.pc += 1;
            break;
        case OP_CALL: {
            if (i.pc + 1 >= i.len) return; /* malformed */
            uint8_t addr = i.code[i.pc + 1];
            if (i.sp >= CALL_STACK_MAX) return; /* stack overflow */
            i.stack[i.sp++] = i.pc + 2;
            i.pc = (size_t)addr;
            break;
        }
        case OP_RET:
            if (i.sp == 0) return; /* stack underflow */
            i.pc = i.stack[--i.sp];
            break;
        case OP_HALT:
            return;
        default:
            /* unknown opcode, halt */
            return;
        }
    }
}
