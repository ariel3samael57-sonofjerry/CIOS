#include "include/service.h"
#include "include/journal.h"
#include "include/kernel.h"
#include "include/observe.h"
#include "include/vfs.h"

static struct service svcs[SVC_MAX];

static int streq(const char *a, const char *b) {
    while (*a && *b && *a == *b) { a++; b++; }
    return *a == 0 && *b == 0;
}

void service_init(void) {
    for (int i = 0; i < SVC_MAX; i++) {
        svcs[i].used = 0;
        svcs[i].state = SVC_STOPPED;
        svcs[i].restarts = 0;
        svcs[i].started_ticks = 0;
        svcs[i].name[0] = 0;
    }
}

int service_register(const char *name) {
    if (!name || !name[0]) return -1;
    for (int i = 0; i < SVC_MAX; i++)
        if (svcs[i].used && streq(svcs[i].name, name))
            return i;
    for (int i = 0; i < SVC_MAX; i++) {
        if (svcs[i].used) continue;
        int n = 0;
        while (name[n] && n < SVC_NAME - 1) {
            svcs[i].name[n] = name[n];
            n++;
        }
        svcs[i].name[n] = 0;
        svcs[i].used = 1;
        svcs[i].state = SVC_STOPPED;
        svcs[i].restarts = 0;
        return i;
    }
    return -1;
}

int service_start(const char *name) {
    int id = service_register(name);
    if (id < 0) return -1;
    if (svcs[id].state == SVC_RUNNING) {
        svcs[id].restarts++;
    }
    svcs[id].state = SVC_RUNNING;
    svcs[id].started_ticks = timer_ticks();
    journal_log(JRN_INFO, name);
    /* annotate with start — keep short */
    {
        char m[JRN_LINE];
        int i = 0;
        const char *p = "svc start ";
        while (*p && i < JRN_LINE - 1) m[i++] = *p++;
        p = name;
        while (*p && i < JRN_LINE - 1) m[i++] = *p++;
        m[i] = 0;
        journal_log(JRN_INFO, m);
    }
    observe_post(OBS_KIND_PROC, (uint32_t)id, 1, 0);
    return 0;
}

int service_stop(const char *name) {
    for (int i = 0; i < SVC_MAX; i++) {
        if (!svcs[i].used || !streq(svcs[i].name, name)) continue;
        svcs[i].state = SVC_STOPPED;
        {
            char m[JRN_LINE];
            int j = 0;
            const char *p = "svc stop ";
            while (*p && j < JRN_LINE - 1) m[j++] = *p++;
            p = name;
            while (*p && j < JRN_LINE - 1) m[j++] = *p++;
            m[j] = 0;
            journal_log(JRN_WARN, m);
        }
        observe_post(OBS_KIND_PROC, (uint32_t)i, 0, 0);
        return 0;
    }
    return -1;
}

int service_status(const char *name) {
    for (int i = 0; i < SVC_MAX; i++) {
        if (svcs[i].used && streq(svcs[i].name, name))
            return svcs[i].state;
    }
    return -1;
}

void service_report(void) {
    console_write("services:\n");
    for (int i = 0; i < SVC_MAX; i++) {
        if (!svcs[i].used) continue;
        console_write("  ");
        console_write(svcs[i].name);
        console_write("  ");
        if (svcs[i].state == SVC_RUNNING) console_write("running");
        else if (svcs[i].state == SVC_FAILED) console_write("failed");
        else console_write("stopped");
        console_write("  rst=");
        console_write_dec((uint64_t)svcs[i].restarts);
        console_write("\n");
    }
}

void service_boot_defaults(void) {
    service_register("journald");
    service_register("observe");
    service_register("policy");
    service_register("agent");
    service_register("net");
    service_start("journald");
    service_start("observe");
    service_start("policy");
    journal_log(JRN_INFO, "boot defaults online");
}


/* Phase W: simple unit files in VFS etc/svc/<name>.unit
 * Format lines: start=1  or  enabled=1
 */
int service_load_units(void) {
    /* Seed default unit text files into VFS */
    vfs_write("etc/svc/journald.unit", "enabled=1\nstart=1\n", -1);
    vfs_write("etc/svc/observe.unit", "enabled=1\nstart=1\n", -1);
    vfs_write("etc/svc/policy.unit", "enabled=1\nstart=1\n", -1);
    vfs_write("etc/svc/agent.unit", "enabled=0\nstart=0\n", -1);
    vfs_write("etc/svc/net.unit", "enabled=1\nstart=0\n", -1);
    journal_log(JRN_INFO, "svc units seeded");
    return 0;
}

int service_apply_units(void) {
    static const char *names[] = {
        "journald", "observe", "policy", "agent", "net", 0
    };
    for (int i = 0; names[i]; i++) {
        char path[48];
        int p = 0;
        const char *pre = "etc/svc/";
        while (*pre) path[p++] = *pre++;
        const char *n = names[i];
        while (*n) path[p++] = *n++;
        const char *suf = ".unit";
        while (*suf) path[p++] = *suf++;
        path[p] = 0;
        char buf[64];
        int rn = vfs_read(path, buf, 63);
        if (rn <= 0) continue;
        buf[rn] = 0;
        int en = 0, stt = 0;
        for (int j = 0; j < rn; j++) {
            if (buf[j] == 'e' && j + 8 < rn && buf[j+7] == '1') en = 1;
            if (buf[j] == 's' && j + 6 < rn && buf[j+5] == '=' && buf[j+6] == '1') stt = 1;
        }
        if (en || stt)
            service_start(names[i]);
    }
    journal_log(JRN_INFO, "svc units applied");
    return 0;
}
