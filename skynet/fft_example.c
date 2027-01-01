/* Basic FFT butterfly step implementation for signal simulation.
 * This file provides a single function that performs one stage of the
 * Cooley‑Tukey FFT algorithm on interleaved real and imaginary arrays.
 * The twiddle factors (cosine and sine components) are supplied by the
 * caller to keep the kernel freestanding and avoid libc dependencies.
 */

#include <stddef.h>

/* Perform one FFT stage.
 *   real, imag : arrays of length 2*len containing the real and imaginary
 *                parts of the input signal.
 *   tw_real, tw_imag : arrays of length len containing the real and imaginary
 *                parts of the twiddle factors for this stage.
 *   len : number of butterfly pairs (half the total number of points).
 *
 * The operation updates the input arrays in‑place.
 */
void fft_step(double *real, double *imag,
              const double *tw_real, const double *tw_imag,
              size_t len)
{
    for (size_t i = 0; i < len; ++i) {
        size_t j = 2 * i;
        double tr = real[j + 1] * tw_real[i] - imag[j + 1] * tw_imag[i];
        double ti = real[j + 1] * tw_imag[i] + imag[j + 1] * tw_real[i];
        double ur = real[j];
        double ui = imag[j];
        real[j]     = ur + tr;
        imag[j]     = ui + ti;
        real[j + 1] = ur - tr;
        imag[j + 1] = ui - ti;
    }
}

/* End of fft_example.c */
