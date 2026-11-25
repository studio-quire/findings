@echo off
rem Stage checks for class 0 of four solids, which holds no known function (so no positive control there): the block
rem sieve against the definition (flat) on the run's own binary, and the search's accept/reject of tuples against plain
rem evaluation (slevel, which covers all three classes). Outputs kept as files (review-five-check.md point 5).
runs\bin\fivecheck_ctl.exe flat 4 0 6 20261115 > runs\check5\r4class\flat_c00.txt 2>&1 || exit /b 1
runs\bin\fivecheck_classes.exe slevel 4 2000 20261115 > runs\check5\r4class\slevel_r4.txt 2>&1 || exit /b 1
echo CHECKSDONE
