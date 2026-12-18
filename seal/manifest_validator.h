#ifndef SEAL_MANIFEST_VALIDATOR_H
#define SEAL_MANIFEST_VALIDATOR_H

#include <stddef.h>

/**
 * Validate a package manifest.
 *
 * The manifest is expected to be a UTF-8 text blob containing at least
 * a line starting with "name:" and a line starting with "version:".
 *
 * @param data Pointer to the manifest data.
 * @param len  Length of the data in bytes.
 * @return 0 if the manifest is valid, -1 otherwise.
 */
int validate_manifest(const char *data, size_t len);

#endif /* SEAL_MANIFEST_VALIDATOR_H */
