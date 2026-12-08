#!/bin/sh
# build.sh [program ...]   Linux or macOS, g++ or clang++ with OpenMP, on x86-64 with AVX2 and BMI2. Builds every
# program (or the ones named) into bin/ (or $BIN). CXX picks the compiler (default g++); CXXFLAGS adds flags.
# macOS: Apple's clang has no OpenMP. Either use Homebrew's (brew install llvm libomp; CXX=$(brew --prefix llvm)/bin/clang++)
# or Homebrew gcc (CXX=g++-14). compat/portable.h maps the MSVC intrinsics the sources use onto gcc/clang builtins,
# compat/intrin.h and compat/windows.h stand in for the two MSVC headers they include.
# Not run here (no gcc or clang on the machine that ran the searches): see README.md, Builds.
set -e
cd "$(dirname "$0")"
HERE=$(pwd)
CXX=${CXX:-g++}
BIN=${BIN:-bin}
mkdir -p "$BIN"
BIN=$(cd "$BIN" && pwd)
PROGS=${*:-r3a r3k r3b_config r3b_explore r3b_probe r3b_scan r3b_known r3b_control r3b_search r3b_test r3b_verify rv3_canon rv3_first scan_luts classify8}
for p in $PROGS; do
    case $p in
        r3a|r3k|classify8) dir=src ;;
        r3b_*) dir=src/r3b ;;
        rv3_*) dir=review ;;
        scan_luts) dir=src/outside ;;
        *) echo "unknown program $p"; exit 1 ;;
    esac
    echo "$p"
    (cd "$dir" && $CXX -O2 -fopenmp -mavx2 -mbmi2 -mpopcnt -std=c++17 $CXXFLAGS -include "$HERE/compat/portable.h" -I"$HERE/compat" "$p.cpp" -o "$BIN/$p")
done
# the run's driver calls these two by the names of the frozen copies that ran
[ -f "$BIN/r3b_control" ] && cp "$BIN/r3b_control" "$BIN/r3b_ctl"
[ -f "$BIN/r3b_search" ] && cp "$BIN/r3b_search" "$BIN/r3b_run"
exit 0
