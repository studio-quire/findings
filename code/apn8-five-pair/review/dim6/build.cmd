@echo off
rem build.cmd <name>: compiles <name>.cpp in this folder to <name>.exe here
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>nul
cd /d %~dp0
cl /nologo /O2 /EHsc /std:c++17 /arch:AVX2 %1.cpp /Fe%1.exe /Fo%1_ || exit /b 1
