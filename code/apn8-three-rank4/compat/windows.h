// Stand-in for <windows.h> on gcc/clang (found through -Icompat): only what src/r3b/r3b_search.cpp and r3b_test.cpp
// use, the CPU time of the calling thread and of the process, which they print beside each node's wall time (the
// 'cpu' field of the R lines). All of it is reported as user time. Not built or run by its author (README.md, Builds).
#pragma once
#if !defined(_WIN32)
#include <cstdint>
#include <ctime>

typedef struct { uint32_t dwLowDateTime, dwHighDateTime; } FILETIME;
typedef union { struct { uint32_t LowPart, HighPart; }; uint64_t QuadPart; } ULARGE_INTEGER;
typedef int HANDLE;

static inline int quire_cpu_time(clockid_t clock, FILETIME* c, FILETIME* e, FILETIME* k, FILETIME* u) {
    timespec ts;
    clock_gettime(clock, &ts);
    uint64_t t = (uint64_t)ts.tv_sec * 10000000ull + (uint64_t)ts.tv_nsec / 100;       // 100 ns units, as FILETIME
    c->dwLowDateTime = c->dwHighDateTime = e->dwLowDateTime = e->dwHighDateTime = k->dwLowDateTime = k->dwHighDateTime = 0;
    u->dwLowDateTime = (uint32_t)t; u->dwHighDateTime = (uint32_t)(t >> 32);
    return 1;
}
static inline HANDLE GetCurrentThread() { return 0; }
static inline HANDLE GetCurrentProcess() { return 0; }
static inline int GetThreadTimes(HANDLE, FILETIME* c, FILETIME* e, FILETIME* k, FILETIME* u) { return quire_cpu_time(CLOCK_THREAD_CPUTIME_ID, c, e, k, u); }
static inline int GetProcessTimes(HANDLE, FILETIME* c, FILETIME* e, FILETIME* k, FILETIME* u) { return quire_cpu_time(CLOCK_PROCESS_CPUTIME_ID, c, e, k, u); }
#endif
