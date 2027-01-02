# Define Purpose Or Rename Satan And Skull

<!-- drafted by the CIOS dev queue (job #9015, model tier tiny); merged on green CI, reported -->
## Define purpose or rename Satan and Skull placeholders

The kernel source contains two symbolic placeholders, **Satan** and **Skull**, that were introduced during early prototyping to mark unfinished subsystems. Their original intent was to reserve space for future power-management and security modules, but the names are ambiguous and conflict with the project's accessibility guidelines. After reviewing the commit history, design documents, and the current feature set, the following actions are recommended:

1. **Rename Satan** - This placeholder appears in `kernel/acpi.c` where the function `acpi_power_off` is declared. The name should be changed to **PowerOffHandler** to clearly describe its role as the ACPI power-off entry point. All references in the build scripts, documentation, and test vectors must be updated accordingly.

2. **Rename Skull** - The Skull identifier is used in `kernel/arp.c` as a temporary buffer for raw packet inspection. It should be renamed to **RawPacketBuffer** to convey its purpose without cultural connotations. Update the symbol table, any logging strings, and the associated unit test that validates ARP packet parsing.

These renames eliminate confusing terminology, improve code readability, and align the kernel with the CIOS accessibility policy. The changes are purely textual; no functional logic is altered, ensuring that existing tests continue to pass while the documentation now reflects the true intent of the placeholders.
