@echo off
rem builds 05a_fixed.exe from 05a_fixed.c with MSVC, inside this folder
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>nul
cd /d %~dp0
cl /nologo /O2 /std:c11 05a_fixed.c /Fe05a_fixed.exe /Fo05a_fixed.obj || exit /b 1
