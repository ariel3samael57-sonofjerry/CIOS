#include <stdint.h>
#include <sched.h>
#include <unistd.h>

typedef struct {
    int cpu_id;
    int nice_level;
} CpuReservation;

static CpuReservation g_reservation = {0, 0};

int cios_forex_reserve_cpu(int cpu_id, int nice_level) {
    if (cpu_id < 0 || cpu_id > 127) return -1;
    if (nice_level < 0 || nice_level > 19) return -1;

    cpu_set_t set;
    CPU_ZERO(&set);
    CPU_SET(cpu_id, &set);

    if (sched_setaffinity(0, sizeof(set), &set) != 0) return -1;

    if (setpriority(PRIO_PROCESS, 0, nice_level) != 0) return -1;

    g_reservation.cpu_id = cpu_id;
    g_reservation.nice_level = nice_level;
    return 0;
}

int cios_forex_release_cpu(void) {
    if (g_reservation.cpu_id == 0 && g_reservation.nice_level == 0) return 0;

    cpu_set_t set;
    CPU_ZERO(&set);
    for (int i = 0; i < 128; i++) CPU_SET(i, &set);

    if (sched_setaffinity(0, sizeof(set), &set) != 0) return -1;

    if (setpriority(PRIO_PROCESS, 0, 0) != 0) return -1;

    g_reservation.cpu_id = 0;
    g_reservation.nice_level = 0;
    return 0;
}

int cios_forex_get_reserved_cpu(void) {
    return g_reservation.cpu_id;
}
