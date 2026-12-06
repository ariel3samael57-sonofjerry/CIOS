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
