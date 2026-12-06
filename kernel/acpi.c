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
    ACPI_TABLE_MADT *madt;
    ACPI_SUBTABLE_HEADER *sub;
    size_t i = 0, off;
    if (ACPI_FAILURE(AcpiGetTable(ACPI_SIG_MADT, 0, (ACPI_TABLE_HEADER **)&madt)))
        return 0;
    off = sizeof(*madt);
    while (off + sizeof(*sub) <= madt->Header.Length && i < max_cpus) {
        sub = (ACPI_SUBTABLE_HEADER *)((uint8_t *)madt + off);
        if (sub->Type == ACPI_MADT_TYPE_LOCAL_APIC) {
            ACPI_MADT_LOCAL_APIC *p = (ACPI_MADT_LOCAL_APIC *)sub;
            if (p->LapicFlags & ACPI_MADT_ENABLED)
                apic_ids[i++] = p->Id;
        }
        off += sub->Length ? sub->Length : 8;
    }
    return (int)i;
}

static uint8_t acpi_checksum(const uint8_t *p, size_t n) {
    uint8_t s = 0; for (size_t i = 0; i < n; i++) s += p[i]; return s;
}

acpi_sdt_header_t *acpi_find_table(const char *sig) {
    (void)sig; return 0;
}
