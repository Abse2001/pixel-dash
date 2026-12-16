/* SPDX-License-Identifier: GPL-3.0-or-later
 * Process-scoped upstream default: keep all MXCSR bits except enabling DAZ/FZ.
 * The original native executable and libraries remain unchanged.
 */
#include <xmmintrin.h>
#include <stdio.h>
__attribute__((constructor)) static void upstream_default_denormal_mode(void) {
 unsigned int before=_mm_getcsr();
 unsigned int after=before|0x8040u;
 _mm_setcsr(after);
 fprintf(stderr,"HDMI controlled FP mode: MXCSR 0x%x -> 0x%x (DAZ/FZ only)\n",before,_mm_getcsr());
}
