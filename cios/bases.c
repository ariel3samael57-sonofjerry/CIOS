#include <stdint.h>
#include <stdbool.h>
#include <string.h>

typedef enum {
    ROLE_USER = 0,
    ROLE_ADMIN = 1,
    ROLE_DELEGATE = 2
} Role;

typedef enum {
    PERM_READ = 1 << 0,
    PERM_WRITE = 1 << 1,
    PERM_DELETE = 1 << 2,
    PERM_ADMIN = 1 << 3
} Permission;

typedef struct {
    uint32_t id;
    char name[32];
    Role role;
    uint32_t permissions;
    bool active;
} User;

typedef struct {
    uint32_t tenant_id;
    uint32_t user_id;
    uint32_t resource_id;
    uint32_t granted_perms;
} AccessGrant;

typedef struct {
    uint32_t actor_id;
    uint32_t target_id;
    uint32_t action;
    bool success;
    uint64_t timestamp;
} AuditEntry;

#define MAX_USERS 16
#define MAX_GRANTS 32
#define MAX_AUDIT 64

typedef struct {
    User users[MAX_USERS];
    int user_count;
    AccessGrant grants[MAX_GRANTS];
    int grant_count;
    AuditEntry audit[MAX_AUDIT];
    int audit_count;
} CiosState;

static CiosState g_state;

void cios_init(void) {
    memset(&g_state, 0, sizeof(CiosState));
}

int cios_create_user(const char *name, Role role, uint32_t perms) {
    if (g_state.user_count >= MAX_USERS) return -1;
    if (!name || strlen(name) >= 32) return -1;
    
    User *u = &g_state.users[g_state.user_count];
    u->id = g_state.user_count + 1;
    memcpy(u->name, name, strlen(name) + 1);
    u->role = role;
    u->permissions = perms;
    u->active = true;
    
    g_state.audit[g_state.audit_count].actor_id = 0;
    g_state.audit[g_state.audit_count].target_id = u->id;
    g_state.audit[g_state.audit_count].action = 1;
    g_state.audit[g_state.audit_count].success = true;
    g_state.audit[g_state.audit_count].timestamp = 0;
    g_state.audit_count++;
    
    g_state.user_count++;
    return u->id;
}

int cios_grant_access(uint32_t tenant_id, uint32_t user_id, uint32_t resource_id, uint32_t perms) {
    if (g_state.grant_count >= MAX_GRANTS) return -1;
    
    User *u = NULL;
    for (int i = 0; i < g_state.user_count; i++) {
        if (g_state.users[i].id == user_id) {
            u = &g_state.users[i];
            break;
        }
    }
    if (!u || !u->active) return -1;
    
    if (u->role != ROLE_ADMIN && (perms & PERM_ADMIN)) {
        g_state.audit[g_state.audit_count].actor_id = user_id;
        g_state.audit[g_state.audit_count].target_id = resource_id;
        g_state.audit[g_state.audit_count].action = 2;
        g_state.audit[g_state.audit_count].success = false;
        g_state.audit[g_state.audit_count].timestamp = 0;
        g_state.audit_count++;
        return -1;
    }
    
    AccessGrant *g = &g_state.grants[g_state.grant_count];
    g->tenant_id = tenant_id;
    g->user_id = user_id;
    g->resource_id = resource_id;
    g->granted_perms = perms;
    
    g_state.audit[g_state.audit_count].actor_id = user_id;
    g_state.audit[g_state.audit_count].target_id = resource_id;
    g_state.audit[g_state.audit_count].action = 2;
    g_state.audit[g_state.audit_count].success = true;
    g_state.audit[g_state.audit_count].timestamp = 0;
    g_state.audit_count++;
    
    g_state.grant_count++;
    return 0;
}

bool cios_check_permission(uint32_t tenant_id, uint32_t user_id, uint32_t resource_id, uint32_t required) {
    User *u = NULL;
    for (int i = 0; i < g_state.user_count; i++) {
        if (g_state.users[i].id == user_id) {
            u = &g_state.users[i];
            break;
        }
    }
    if (!u || !u->active) return false;
    
    if (u->role == ROLE_ADMIN) return true;
    
    for (int i = 0; i < g_state.grant_count; i++) {
        AccessGrant *g = &g_state.grants[i];
        if (g->tenant_id == tenant_id && g->user_id == user_id && g->resource_id == resource_id) {
            if ((g->granted_perms & required) == required) {
                return true;
            }
        }
    }
    return false;
}

const AuditEntry *cios_get_audit(int index) {
    if (index < 0 || index >= g_state.audit_count) return NULL;
    return &g_state.audit[index];
}

int cios_audit_count(void) {
    return g_state.audit_count;
}
