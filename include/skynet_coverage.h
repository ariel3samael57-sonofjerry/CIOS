#ifndef SKYNET_COVERAGE_H
#define SKYNET_COVERAGE_H

#include <stddef.h>
#include <stdint.h>

/**
 * Generate a bitmap of opcode coverage for a Skynet bytecode buffer.
 *
 * Each bit i (0 <= i < 64) in *bitmap is set if opcode i appears in the
 * bytecode. Opcodes >= 64 are ignored.
 *
 * @param code   Pointer to the bytecode buffer.
 * @param size   Size of the buffer in bytes.
 * @param bitmap Output pointer to a 64‑bit bitmap that will receive the coverage.
 * @return 0 on success, -1 on invalid arguments.
 */
int skynet_coverage_report(const uint8_t *code, size_t size, uint64_t *bitmap);

#endif /* SKYNET_COVERAGE_H */
