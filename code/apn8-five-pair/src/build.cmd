@echo off
rem build.cmd <source name without .cpp> [exe name]
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>nul
cd /d %~dp0
if not exist ..\runs\bin mkdir ..\runs\bin
set OUT=%2
if "%OUT%"=="" set OUT=%1
cl /nologo /O2 /openmp /EHsc /std:c++17 /arch:AVX2 %1.cpp /Fe..\runs\bin\%OUT%.exe /Fo..\runs\bin\%OUT%_ || exit /b 1
