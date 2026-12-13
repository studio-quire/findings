@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
cd /d %~dp0..\..\..\apn
cl /nologo /O2 /arch:AVX2 /EHsc /std:c++17 /Fo..\runs\shittu\p440\ /Fe..\runs\bin\%1.exe shittu440.cpp
