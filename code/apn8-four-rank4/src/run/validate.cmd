@echo off
rem r4k3 against fivecheck on k = 4 representatives (full searches, no symmetry), then planted e = 5 tests
set D=runs\check5\k3\val
if not exist %D% mkdir %D%
runs\bin\r4k3.exe search tuple 1 1 20 14 23 %D%\c1_5203.txt first=point || exit /b 1
runs\bin\r4k3.exe search tuple 1 0 0 0 6 %D%\c1_0004.txt first=point || exit /b 1
runs\bin\r4k3.exe search tuple 1 0 2 3 19 %D%\c1_0551.txt first=point || exit /b 1
runs\bin\r4k3.exe search tuple 2 0 7 14 14 %D%\c2_0230.txt first=point || exit /b 1
runs\bin\r4k3.exe plant runs/check5/r4class/found_c01_full.txt 1 3 %D%\plant_c01_1_light.txt planted first=light || exit /b 1
runs\bin\r4k3.exe plant runs/check5/r4class/found_c01_full.txt 1 3 %D%\plant_c01_1_point.txt planted first=point || exit /b 1
runs\bin\r4k3.exe plant runs/check5/r4class/found_c02_full.txt 1 3 %D%\plant_c02_1_light.txt planted first=light || exit /b 1
runs\bin\r4k3.exe plant runs/check5/r4class/found_c02_full.txt 1 3 %D%\plant_c02_1_point.txt planted first=point || exit /b 1
echo VALDONE
