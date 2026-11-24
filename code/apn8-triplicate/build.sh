#!/bin/sh
# build.sh [program ...]   Linux or macOS, g++ or clang++ with OpenMP. Builds every program (or the ones named)
# into bin/ (or $BIN). CXX picks the compiler (default g++); CXXFLAGS adds flags (e.g. -march=native).
# macOS: Apple's clang has no OpenMP. Either use Homebrew's (brew install llvm libomp; CXX=$(brew --prefix llvm)/bin/clang++)
# or Homebrew gcc (CXX=g++-14). compat/portable.h maps the MSVC intrinsics the sources use onto gcc/clang builtins.
# Not run here (no gcc on the machine that ran the searches): see README.md.
set -e
cd "$(dirname "$0")"
CXX=${CXX:-g++}
BIN=${BIN:-bin}
mkdir -p "$BIN"
PROGS=${*:-t64_solve t64_each t64_census t64_calib classify8}
for p in $PROGS; do
    echo "$p"
    $CXX -O2 -fopenmp -std=c++17 $CXXFLAGS -include compat/portable.h -Icompat "src/$p.cpp" -o "$BIN/$p"
done
