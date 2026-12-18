@echo off
rem run from the bundle root
set C=runs\rm38\langevin\B-4-7-7.dat
set O=runs\rm38\t11\rec
runs\bin\t11rec.exe %C% %O%\t11_deg5.txt 30000 0 5 20
echo deg5 exit %errorlevel% >> %O%\exits.txt
runs\bin\t11rec.exe %C% %O%\t11_deg4.txt 30000 0 4 20
echo deg4 exit %errorlevel% >> %O%\exits.txt
runs\bin\t11rec.exe %C% %O%\t11_deg7.txt 30000 17 7 17
echo deg7 exit %errorlevel% >> %O%\exits.txt
runs\bin\t11rec.exe %C% %O%\t11_deg6.txt 30000 0 6 18
echo deg6 exit %errorlevel% >> %O%\exits.txt
