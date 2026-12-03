#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
using std::isfinite;
constexpr float PI = 3.14159265358979323846f;
extern unsigned long manualClock;
inline unsigned long millis() { return manualClock; }
template<class T> T constrain(T v,T lo,T hi) { return std::max(lo,std::min(hi,v)); }
struct ManualSerial { void println(const char*) {} };
inline ManualSerial Serial;
