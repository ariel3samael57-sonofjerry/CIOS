#include <stdint.h>
#include <stdbool.h>
#include <string.h>

typedef enum {
    MODULE_QUEUE = 0,
    MODULE_OS,
    MODULE_SECURITY,
    MODULE_FOREX,
    MODULE_INCOME,
    MODULE_LANGUAGES,
    MODULE_MODELS,
    MODULE_COUNT
} ModuleId;

typedef struct {
    ModuleId id;
    uint32_t pending_tasks;
    uint32_t completed_tasks;
    bool active;
} ModuleState;

typedef struct {
    ModuleState modules[MODULE_COUNT];
    uint64_t total_processed;
    uint64_t total_failed;
    bool system_active;
} ImprovementSystem;

void improvement_system_init(ImprovementSystem *sys) {
    if (!sys) return;
    memset(sys, 0, sizeof(ImprovementSystem));
    sys->system_active = true;
    for (int i = 0; i < MODULE_COUNT; i++) {
        sys->modules[i].id = (ModuleId)i;
        sys->modules[i].active = true;
    }
}

bool improvement_system_enqueue(ImprovementSystem *sys, ModuleId module_id) {
    if (!sys || !sys->system_active) return false;
    if (module_id >= MODULE_COUNT) return false;
    if (!sys->modules[module_id].active) return false;
    
    sys->modules[module_id].pending_tasks++;
    return true;
}

bool improvement_system_process(ImprovementSystem *sys, ModuleId module_id) {
    if (!sys || !sys->system_active) return false;
    if (module_id >= MODULE_COUNT) return false;
    if (!sys->modules[module_id].active) return false;
    if (sys->modules[module_id].pending_tasks == 0) return false;

    sys->modules[module_id].pending_tasks--;
    sys->modules[module_id].completed_tasks++;
    sys->total_processed++;
    return true;
}

bool improvement_system_fail(ImprovementSystem *sys, ModuleId module_id) {
    if (!sys || !sys->system_active) return false;
    if (module_id >= MODULE_COUNT) return false;
    if (!sys->modules[module_id].active) return false;

    sys->total_failed++;
    return true;
}

void improvement_system_deactivate_module(ImprovementSystem *sys, ModuleId module_id) {
    if (!sys || module_id >= MODULE_COUNT) return;
    sys->modules[module_id].active = false;
}

void improvement_system_activate_module(ImprovementSystem *sys, ModuleId module_id) {
    if (!sys || module_id >= MODULE_COUNT) return;
    sys->modules[module_id].active = true;
}

uint64_t improvement_system_get_total_processed(const ImprovementSystem *sys) {
    if (!sys) return 0;
    return sys->total_processed;
}

uint64_t improvement_system_get_total_failed(const ImprovementSystem *sys) {
    if (!sys) return 0;
    return sys->total_failed;
}

bool improvement_system_is_active(const ImprovementSystem *sys) {
    if (!sys) return false;
    return sys->system_active;
}

void improvement_system_shutdown(ImprovementSystem *sys) {
    if (!sys) return;
    sys->system_active = false;
}

uint32_t improvement_system_get_pending(const ImprovementSystem *sys, ModuleId module_id) {
    if (!sys || module_id >= MODULE_COUNT) return 0;
    return sys->modules[module_id].pending_tasks;
}

uint32_t improvement_system_get_completed(const ImprovementSystem *sys, ModuleId module_id) {
    if (!sys || module_id >= MODULE_COUNT) return 0;
    return sys->modules[module_id].completed_tasks;
}

bool improvement_system_module_active(const ImprovementSystem *sys, ModuleId module_id) {
    if (!sys || module_id >= MODULE_COUNT) return false;
    return sys->modules[module_id].active;
}

void improvement_system_reset(ImprovementSystem *sys) {
    if (!sys) return;
    improvement_system_init(sys);
}

bool improvement_system_validate(const ImprovementSystem *sys) {
    if (!sys) return false;
    if (!sys->system_active) return false;
    for (int i = 0; i < MODULE_COUNT; i++) {
        if (sys->modules[i].id != (ModuleId)i) return false;
    }
    return true;
}

uint64_t improvement_system_get_total_tasks(const ImprovementSystem *sys) {
    if (!sys) return 0;
    uint64_t total = 0;
    for (int i = 0; i < MODULE_COUNT; i++) {
        total += sys->modules[i].pending_tasks;
        total += sys->modules[i].completed_tasks;
    }
    return total;
}

bool improvement_system_drain_module(ImprovementSystem *sys, ModuleId module_id) {
    if (!sys || !sys->system_active) return false;
    if (module_id >= MODULE_COUNT) return false;
    if (!sys->modules[module_id].active) return false;

    bool processed_any = false;
    while (sys->modules[module_id].pending_tasks > 0) {
        if (improvement_system_process(sys, module_id)) {
            processed_any = true;
        } else {
            break;
        }
    }
    return processed_any;
}
