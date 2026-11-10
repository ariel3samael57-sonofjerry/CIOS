#include "include/recover.h"
#include "include/vfs.h"
#include "include/journal.h"
#include "include/diskfs.h"
#include "include/kernel.h"

void recover_boot(void) {
    char buf[32];
    int n = vfs_read("var/run/boot.ok", buf, 31);
    if (n <= 0) {
        journal_log(JRN_WARN, "recovery: unclean or first boot");
        console_write("recover: unclean shutdown or first boot\n");
        /* reload prior journal if any */
        if (journal_load() == 0)
            console_write("recover: prior journal loaded\n");
    } else {
        journal_log(JRN_INFO, "recovery: clean boot marker found");
        journal_load(); /* still merge history */
    }
    /* clear clean marker until orderly exit */
    vfs_write("var/run/boot.ok", "", 0);
}

int recover_mark_clean(void) {
    journal_flush();
    if (vfs_write("var/run/boot.ok", "ok\n", 3) < 0)
        return -1;
    diskfs_sync();
    journal_log(JRN_INFO, "recovery: marked clean");
    return 0;
}
