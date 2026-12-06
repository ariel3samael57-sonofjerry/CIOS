#include <acpica/acpi.h>
#include <kernel/panic.h>

void acpi_power_off(void) {
    ACPI_STATUS status;

    status = AcpiExecuteObject("PowerOff", NULL);
    if (ACPI_FAILURE(status)) {
        panic("Failed to execute PowerOff ACPI method");
    }
}

void acpi_reboot(void) {
    ACPI_STATUS status;

    status = AcpiExecuteObject("Reboot", NULL);
    if (ACPI_FAILURE(status)) {
        panic("Failed to execute Reboot ACPI method");
    }
}

void acpi_shutdown(void) {
    ACPI_STATUS status;

    status = AcpiExecuteObject("Shutdown", NULL);
    if (ACPI_FAILURE(status)) {
        panic("Failed to execute Shutdown ACPI method");
    }
}

void acpi_restart(void) {
    ACPI_STATUS status;

    status = AcpiExecuteObject("Restart", NULL);
    if (ACPI_FAILURE(status)) {
        panic("Failed to execute Restart ACPI method");
    }
}

int acpi_madt_parse_cpus(uint32_t *apic_ids, size_t max_cpus) {
    (void)apic_ids; (void)max_cpus;
    return 0;
}

static uint8_t acpi_checksum(const uint8_t *p, size_t n) {
    uint8_t s = 0; for (size_t i = 0; i < n; i++) s += p[i]; return s;
}

acpi_sdt_header_t *acpi_find_table(const char *sig) {
    (void)sig; return 0;
}
