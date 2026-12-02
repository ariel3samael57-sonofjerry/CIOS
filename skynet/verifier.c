#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>

/*
 * Skynet Bytecode Verifier
 * Static checks to prevent invalid memory access before execution.
 * Paper/testnet only. No mainnet, no real wallets, no secrets.
 */

typedef enum {
    SKYNET_OP_NOP = 0x00,
    SKYNET_OP_LOAD = 0x01,
    SKYNET_OP_STORE = 0x02,
    SKYNET_OP_ADD = 0x03,
    SKYNET_OP_SUB = 0x04,
    SKYNET_OP_JMP = 0x05,
    SKYNET_OP_JZ = 0x06,
    SKYNET_OP_HALT = 0xFF
} SkynetOp;

typedef struct {
    uint8_t op;
    uint16_t operand;
} SkynetInstr;

typedef struct {
    const SkynetInstr *code;
    size_t len;
    bool valid;
    char error[64];
} SkynetVerifierResult;

static bool is_valid_jump_target(const SkynetInstr *code, size_t len, uint16_t target) {
    if (target >= len) {
        return false;
    }
    // Ensure we don't jump into the middle of an instruction (if variable length existed)
    // For fixed 3-byte instructions, any index is valid as long as it's in bounds.
    return true;
}

static bool verify_memory_bounds(const SkynetInstr *instr, size_t mem_size) {
    // Simplified check: operand must be within memory bounds
    // In a real system, this would depend on the specific op and memory layout
    if (instr->operand >= mem_size) {
        return false;
    }
    return true;
}

SkynetVerifierResult skynet_verify_bytecode(const SkynetInstr *code, size_t len, size_t mem_size) {
    SkynetVerifierResult result = {
        .code = code,
        .len = len,
        .valid = true,
        .error = {0}
    };

    if (code == NULL || len == 0) {
        result.valid = false;
        __builtin_strncpy(result.error, "Empty or null bytecode", sizeof(result.error) - 1);
        return result;
    }

    for (size_t i = 0; i < len; i++) {
        SkynetOp op = (SkynetOp)code[i].op;

        switch (op) {
            case SKYNET_OP_LOAD:
            case SKYNET_OP_STORE:
                if (!verify_memory_bounds(&code[i], mem_size)) {
                    result.valid = false;
                    __builtin_snprintf(result.error, sizeof(result.error), 
                                       "Memory access out of bounds at instr %zu", i);
                    return result;
                }
                break;

            case SKYNET_OP_JMP:
            case SKYNET_OP_JZ:
                if (!is_valid_jump_target(code, len, code[i].operand)) {
                    result.valid = false;
                    __builtin_snprintf(result.error, sizeof(result.error), 
                                       "Invalid jump target at instr %zu", i);
                    return result;
                }
                break;

            case SKYNET_OP_NOP:
            case SKYNET_OP_ADD:
            case SKYNET_OP_SUB:
            case SKYNET_OP_HALT:
                // No additional checks needed
                break;

            default:
                result.valid = false;
                __builtin_snprintf(result.error, sizeof(result.error), 
                                   "Unknown opcode 0x%02X at instr %zu", 
                                   code[i].op, i);
                return result;
        }
    }

    // Check that the last instruction is HALT
    if (code[len - 1].op != SKYNET_OP_HALT) {
        result.valid = false;
        __builtin_strncpy(result.error, "Bytecode must end with HALT", sizeof(result.error) - 1);
        return result;
    }

    return result;
}

// Helper for testing
bool skynet_bytecode_is_valid(const SkynetInstr *code, size_t len, size_t mem_size) {
    SkynetVerifierResult res = skynet_verify_bytecode(code, len, mem_size);
    return res.valid;
}

const char *skynet_get_last_error(const SkynetVerifierResult *result) {
    if (result == NULL) {
        return "NULL result";
    }
    return result->error;
}
