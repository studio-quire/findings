@echo off
rem The orbit the r = 4 classification skipped (apn/r4-classify.md, "The skipped orbit"): class 2's representative 325,
rem tuple 5 21 12 21, B1+B2+B3+B4 = 0. Binary runs/bin/r4k3_v1.exe, built from apn/r4k3.cpp at a80a1f0 (sha256
rem 570b437c702c3ce6...). First this binary's own k = 4 comparisons against fivecheck (once), then the orbit, lightest
rem coset first up to Stab(S). Resumable: a rerun skips finished comparisons and finished first-level tasks.
set OMP_NUM_THREADS=16
set D=runs\check5\k3\v1
if not exist %D% mkdir %D%
if exist %D%\k4ok.txt goto orbit
runs\bin\r4k3_v1.exe search tuple 1 1 20 14 23 %D%\c1_5203.txt first=point || exit /b 1
runs\bin\r4k3_v1.exe search tuple 1 0 0 0 6 %D%\c1_0004.txt first=point || exit /b 1
runs\bin\r4k3_v1.exe search tuple 1 0 2 3 19 %D%\c1_0551.txt first=point || exit /b 1
runs\bin\r4k3_v1.exe search tuple 2 0 7 14 14 %D%\c2_0230.txt first=point || exit /b 1
python apn\r4k3_compare.py %D%\c1_5203.txt runs\check5\c4c01\l_r4_c01_005203.txt || exit /b 1
python apn\r4k3_compare.py %D%\c1_0004.txt runs\check5\c4c01\l_r4_c01_000004.txt || exit /b 1
python apn\r4k3_compare.py %D%\c1_0551.txt runs\check5\c4c01\l_r4_c01_000551.txt || exit /b 1
python apn\r4k3_compare.py %D%\c2_0230.txt runs\check5\c4c02\l_r4_c02_000230.txt || exit /b 1
echo k4 comparisons equal > %D%\k4ok.txt
echo K4OK
:orbit
runs\bin\r4k3_v1.exe search tuple 2 5 21 12 21 runs\check5\k3\orbit325.txt sym first=light || exit /b 1
echo ORBITDONE
