#include "include/display.h"
#include "include/kernel.h"
#include "include/proc.h"
#include "include/journal.h"

static int owner_mode;
static int owner_pid;

void display_init(void) {
    owner_mode = DISP_NONE;
    owner_pid = 0;
}

int display_claim(int mode) {
    if (mode != DISP_KERNEL && mode != DISP_USER)
        return -1;
    /* Userspace claim replaces kernel; kernel claim only if free or was kernel */
    if (owner_mode == DISP_USER && mode == DISP_KERNEL)
        return -1;
    owner_mode = mode;
    if (mode == DISP_USER)
        owner_pid = proc_getpid();
    else
        owner_pid = 0;
    journal_log(JRN_INFO, mode == DISP_USER ? "display claim user" : "display claim kernel");
    return 0;
}

void display_release(void) {
    owner_mode = DISP_NONE;
    owner_pid = 0;
    journal_log(JRN_INFO, "display release");
}

int display_owner(void) { return owner_mode; }

int display_compositor_active(void) { return owner_mode == DISP_USER; }
int display_owner_pid(void) { return owner_pid; }

int display_may_draw(void) {
    if (owner_mode == DISP_NONE)
        return 1; /* free-for-all until claimed */
    if (owner_mode == DISP_KERNEL)
        return 1; /* kernel path always may */
    /* DISP_USER: only owning pid (or kernel syscalls from that process) */
    int pid = proc_getpid();
    if (pid == owner_pid || pid <= 1)
        return 1;
    return 0;
}

void display_report(void) {
    console_write("display: owner=");
    if (owner_mode == DISP_NONE) console_write("none");
    else if (owner_mode == DISP_KERNEL) console_write("kernel");
    else console_write("userspace");
    console_write(" pid=");
    console_write_dec((uint64_t)(uint32_t)owner_pid);
    console_write("\n");
}
