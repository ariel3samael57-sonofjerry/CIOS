/*
 * Copyright (c) 2023 Your Company Name. All rights reserved.
 *
 * This software is provided "as is", without warranty of any kind,
 * express or implied, including but not limited to the warranties
 * of merchantability, fitness for a particular purpose and
 * noninfringement. In no event shall the authors or copyright holders
 * be liable for any claim, damages or other liability, whether in an
 * action of contract, tort or otherwise, arising from, out of or in
 * connection with the software or the use or other dealings in the
 * software.
 */

#include <seal/engres/physics_stepper.h>

void engres_physics_stepper(double dt, double mass, double force_x, double force_y, double &velocity_x, double &velocity_y, double &position_x, double &position_y) {
    // Dimensional analysis check
    if (dt <= 0 || mass <= 0 || force_x == 0 && force_y == 0) {
        return;
    }

    // Update velocity
    velocity_x += force_x / mass * dt;
    velocity_y += force_y / mass * dt;

    // Update position
    position_x += velocity_x * dt;
    position_y += velocity_y * dt;
}
