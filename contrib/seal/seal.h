/*
 * contrib/seal/seal.h
 * SEAL package/module system for CIOS kernel
 * Freestanding C11, no libc
 */

#ifndef SEAL_H
#define SEAL_H

#include <stdint.h>
#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

/* Maximum number of modules that can be registered */
#define SEAL_MAX_MODULES 64

/* Maximum module name length */
#define SEAL_MAX_NAME_LEN 32

/* Module state */
typedef enum {
    SEAL_MODULE_UNLOADED = 0,
    SEAL_MODULE_LOADED,
    SEAL_MODULE_ACTIVE,
    SEAL_MODULE_ERROR
} seal_module_state_t;

/* Module entry point types */
typedef int (*seal_init_fn)(void);
typedef void (*seal_shutdown_fn)(void);

/* Module descriptor */
typedef struct {
    char name[SEAL_MAX_NAME_LEN];
    seal_module_state_t state;
    seal_init_fn init;
    seal_shutdown_fn shutdown;
    void *context;
    uint32_t version;
} seal_module_t;

/* SEAL registry */
typedef struct {
    seal_module_t modules[SEAL_MAX_MODULES];
    uint32_t count;
    uint32_t active_count;
} seal_registry_t;

/* Initialize the SEAL registry */
void seal_registry_init(seal_registry_t *reg);

/* Register a module */
int seal_register_module(seal_registry_t *reg, const char *name, 
                          seal_init_fn init, seal_shutdown_fn shutdown,
                          void *context, uint32_t version);

/* Load a module by name */
int seal_load_module(seal_registry_t *reg, const char *name);

/* Unload a module by name */
int seal_unload_module(seal_registry_t *reg, const char *name);

/* Get module by name */
seal_module_t *seal_get_module(seal_registry_t *reg, const char *name);

/* Get module by index */
seal_module_t *seal_get_module_by_index(seal_registry_t *reg, uint32_t index);

/* Load all registered modules */
int seal_load_all(seal_registry_t *reg);

/* Unload all active modules */
int seal_unload_all(seal_registry_t *reg);

/* Get registry statistics */
void seal_get_stats(const seal_registry_t *reg, uint32_t *total,
                    uint32_t *active, uint32_t *errors);

#ifdef __cplusplus
}
#endif

#endif /* SEAL_H */
