/*
 * Copyright (c) 2023 Your Company Name
 *
 * Permission is hereby granted, free of charge, to any person obtaining a copy
 * of this software and associated documentation files (the "Software"), to deal
 * in the Software without restriction, including without limitation the rights
 * to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
 * copies of the Software, and to permit persons to whom the Software is
 * furnished to do so, subject to the following conditions:
 *
 * The above copyright notice and this permission notice shall be included in all
 * copies or substantial portions of the Software.
 *
 * THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
 * IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
 * FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
 * AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
 * LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
 * OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
 * SOFTWARE.
 */

#include <stdint.h>
#include <stdbool.h>

#ifdef __x86_64__
#include <skynet/x86_64_gpio.h>
#elif defined(__aarch64__)
#include <skynet/aarch64_gpio.h>
#elif defined(__riscv64__)
#include <skynet/riscv64_gpio.h>
#else
#error "Unsupported architecture"
#endif

bool gpio_init(void) {
    return true;
}

void gpio_set_pin(uint8_t pin, bool value) {
    // Implementation depends on the architecture
}

bool gpio_get_pin(uint8_t pin) {
    // Implementation depends on the architecture
    return false;
}
