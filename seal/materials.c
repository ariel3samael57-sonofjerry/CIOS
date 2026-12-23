#include <stdint.h>

typedef struct {
    const char* name;
    float density;
    float thermal_conductivity;
    float specific_heat;
} Material;

static const Material materials[] = {
    {"steel", 7850.0f, 50.0f, 490.0f},
    {"aluminum", 2700.0f, 205.0f, 900.0f},
    {"copper", 8960.0f, 401.0f, 385.0f},
    {"titanium", 4500.0f, 22.0f, 520.0f},
    {"glass", 2500.0f, 1.0f, 840.0f},
    {"concrete", 2400.0f, 1.4f, 880.0f},
    {"wood", 700.0f, 0.15f, 1700.0f},
    {"plastic", 950.0f, 0.2f, 1000.0f}
};

static const size_t MATERIAL_COUNT = sizeof(materials) / sizeof(materials[0]);

int seal_material_lookup(const char* name, Material* out) {
    if (!name || !out) return -1;
    
    for (size_t i = 0; i < MATERIAL_COUNT; i++) {
        const char* mname = materials[i].name;
        if (!mname) continue;
        
        int match = 1;
        while (*mname && *name) {
            char a = *mname;
            char b = *name;
            if (a >= 'A' && a <= 'Z') a += 32;
            if (b >= 'A' && b <= 'Z') b += 32;
            if (a != b) {
                match = 0;
                break;
            }
            mname++;
            name++;
        }
        if (*mname != *name) match = 0;
        
        if (match) {
            *out = materials[i];
            return 0;
        }
    }
    return -1;
}
