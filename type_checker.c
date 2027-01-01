/* Minimal type checker with unit annotation support for AI language.
 * Freestanding C11, no libc dependencies.
 * Provides basic type validation and optional unit handling.
 */

/* Type kinds supported */
typedef enum {
    TYPE_INT,
    TYPE_FLOAT,
    TYPE_UNIT   /* Represents a unit annotation without a base type */
} TypeKind;

/* Simple type descriptor */
typedef struct {
    TypeKind kind;
    const char *unit;   /* NULL if no unit annotation */
} TypeDesc;

/* Validate a type string and optional unit.
 * Returns 0 on success, -1 on failure.
 * Supported type strings: "int", "float".
 * Unit strings may be any non‑empty ASCII identifier.
 */
static int type_check_with_units(const char *type_str, const char *unit_str)
{
    TypeDesc td = { .unit = unit_str };

    if (type_str == 0) {
        return -1;
    }

    /* Determine base type */
    if (type_str[0] == 'i' && type_str[1] == 'n' && type_str[2] == 't' && type_str[3] == '\0') {
        td.kind = TYPE_INT;
    } else if (type_str[0] == 'f' && type_str[1] == 'l' && type_str[2] == 'o' && type_str[3] == 'a' && type_str[4] == 't' && type_str[5] == '\0') {
        td.kind = TYPE_FLOAT;
    } else {
        return -1; /* Unknown base type */
    }

    /* Unit annotation is optional; if present, ensure it is non‑empty */
    if (unit_str != 0) {
        const char *p = unit_str;
        if (*p == '\0') {
            return -1; /* Empty unit not allowed */
        }
        /* Simple check: only alphanumeric and '_' */
        while (*p) {
            char c = *p;
            if (!((c >= 'a' && c <= 'z') ||
                  (c >= 'A' && c <= 'Z') ||
                  (c >= '0' && c <= '9') ||
                  (c == '_'))) {
                return -1; /* Invalid character in unit */
            }
            ++p;
        }
    }

    return 0; /* Valid type with optional unit */
}

/* Exported symbol for external callers (if needed) */
int check_type(const char *type_str, const char *unit_str)
{
    return type_check_with_units(type_str, unit_str);
}

