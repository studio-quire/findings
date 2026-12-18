@echo off
rem run from the bundle root
runs\bin\p22.exe scan "127+123+234+345+456+567+617" 44 120 9101 > runs\rm38\p22\orbits\class10-w44-s120.txt 2>&1
echo class10 exit %errorlevel% >> runs\rm38\p22\orbits\exits.txt
runs\bin\p22.exe scan "127+234+125+457+245+167+126" 44 120 9111 > runs\rm38\p22\orbits\class11-w44-s120.txt 2>&1
echo class11 exit %errorlevel% >> runs\rm38\p22\orbits\exits.txt
