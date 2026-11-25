#!/bin/sh
# build.sh [program ...]   Linux or macOS, g++ or clang++ with OpenMP, on x86-64 (the sieves use AVX2). Builds every
# program (or the ones named) into bin/ (or $BIN). CXX picks the compiler (default g++); CXXFLAGS adds flags.
# macOS: Apple's clang has no OpenMP. Either use Homebrew's (brew install llvm libomp; CXX=$(brew --prefix llvm)/bin/clang++)
# or Homebrew gcc (CXX=g++-14). compat/portable.h maps the MSVC intrinsics the sources use onto gcc/clang builtins.
# Not run here (no gcc on the machine that ran the searches): see README.md.
set -e
cd "$(dirname "$0")"
CXX=${CXX:-g++}
BIN=${BIN:-bin}
mkdir -p "$BIN"
PROGS=${*:-fivecheck_ctl fivecheck_classes fivecheck_configs r4k3 k3b_b k3b_b_70a14d7 k3b_config k3b_explore k3b_known k3b_scan rv_r4 classify8}
for p in $PROGS; do
    case $p in
        fivecheck_ctl) src=src/fivecheck_sieve_bff5505.cpp ;;
        fivecheck_classes|fivecheck_configs|r4k3|classify8) src=src/$p.cpp ;;
        k3b_*) src=src/k3b/$p.cpp ;;
        rv_r4) src=review/rv_r4.cpp ;;
        *) echo "unknown program $p"; exit 1 ;;
    esac
    echo "$p"
    $CXX -O2 -fopenmp -mavx2 -std=c++17 $CXXFLAGS -include compat/portable.h -Icompat "$src" -o "$BIN/$p"
done
