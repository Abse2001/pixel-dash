// SPDX-License-Identifier: GPL-3.0-or-later
#include "excitation.h"
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <string>
int main(int argc,char**argv) {
 if(argc!=5) return 2;
 double f0=std::strtod(argv[1],nullptr),fc=std::strtod(argv[2],nullptr),dt=std::strtod(argv[3],nullptr);
 Excitation e;e.Reset(dt);e.SetupGaussianPulse(f0,fc);
 if(!e.buildExcitationSignal(95934)) return 3;
 std::string prefix=argv[4];
 std::ofstream v(prefix+"-V.f32",std::ios::binary),i(prefix+"-I.f32",std::ios::binary);
 v.write(reinterpret_cast<const char*>(e.GetVoltageSignal()),4*e.GetLength());
 i.write(reinterpret_cast<const char*>(e.GetCurrentSignal()),4*e.GetLength());
 if(!v||!i) return 4;
 std::printf("{\"length\":%u,\"dtSeconds\":%.17g,\"f0Hz\":%.17g,\"fcHz\":%.17g,\"fmaxHz\":%.17g,\"nyquistSteps\":%u,\"peakStep\":%u}\n",e.GetLength(),dt,e.GetCenterFreq(),e.GetCutOffFreq(),e.GetMaxFrequency(),e.GetNyquistNum(),e.GetMaxExcitationTimestep());
}
