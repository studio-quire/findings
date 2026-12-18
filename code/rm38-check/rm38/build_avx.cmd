@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
cd /d "%~dp0.."
if not exist runs\bin mkdir runs\bin
cl /O2 /arch:AVX2 /EHsc /nologo rm38\%1.cpp /Fe:runs\bin\%2.exe /Fo:runs\bin\%2_.obj
