#include <stdint.h>

int dim_force(int mass, int accel) {
    /* [M][L][T]-2 */
    return mass * accel;
}
