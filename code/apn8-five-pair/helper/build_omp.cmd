@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>nul
cd /d %~dp0
cl /nologo /O2 /openmp /EHsc /std:c++17 %1.cpp /Fe%1.exe /Fo%1.obj || exit /b 1
