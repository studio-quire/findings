#!/bin/bash
# Fetch and build drat-trim / lrat-check for the p440sat certificates (apn/shittu440-second.md) with MSVC.
# Claude Opus 5.5, 2026-12-11.  Two changes to the public source, both needed on Windows: `long` widened to
# `long long` (it is 32-bit there and drat-trim keeps clause offsets in it), and the proof opened in binary mode
# ("rb"; text mode turns CR LF into LF and stops at 0x1A, which breaks binary DRAT).  lrat-check builds unchanged.
#   bash apn/p440sat_drattrim.sh      (from the gleaner root; writes runs/shittu/p440sat/{dl,tools,bin})
set -e
D=runs/shittu/p440sat
mkdir -p $D/dl/drat-trim $D/tools/compat/sys $D/bin
curl -sSL -o $D/dl/drat-trim/drat-trim.c https://raw.githubusercontent.com/marijnheule/drat-trim/master/drat-trim.c
curl -sSL -o $D/dl/drat-trim/lrat-check.c https://raw.githubusercontent.com/marijnheule/drat-trim/master/lrat-check.c
sed -E 's/\blong\b/long long/g; s/%li/%lli/g; s/%ld/%lld/g; s/%lu/%llu/g; s/fopen \(argv\[2\], "r"\)/fopen (argv[2], "rb")/g' \
  $D/dl/drat-trim/drat-trim.c > $D/tools/drat-trim-ll.c
cp $D/dl/drat-trim/lrat-check.c $D/tools/lrat-check-ll.c
cat > $D/tools/compat/sys/time.h <<'EOF'
/* minimal sys/time.h for MSVC builds of drat-trim and lrat-check (p440sat) */
#pragma once
#include <stdio.h>
#include <time.h>
struct timeval { long long tv_sec; long long tv_usec; };
static int gettimeofday(struct timeval* tv, void* tz) {
  struct timespec ts; (void)tz;
  timespec_get(&ts, TIME_UTC);
  tv->tv_sec = (long long)ts.tv_sec; tv->tv_usec = (long long)(ts.tv_nsec / 1000);
  return 0;
}
#define getc_unlocked _getc_nolock
EOF
cat > $D/tools/build.cmd <<'EOF'
@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>nul
cd /d %~dp0
cl /nologo /O2 /I compat drat-trim-ll.c /Fe..\bin\drat-trim.exe /Fo..\bin\drat-trim.obj || exit /b 1
cl /nologo /O2 /I compat lrat-check-ll.c /Fe..\bin\lrat-check.exe /Fo..\bin\lrat-check.obj || exit /b 1
EOF
sed -i 's/$/\r/' $D/tools/build.cmd
cmd //c "$(echo $D | sed 's#/#\\#g')\\tools\\build.cmd"
