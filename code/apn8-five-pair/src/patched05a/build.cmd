@echo off
rem builds 05a_lift.exe from 05a_lift.c with MSVC, inside this folder
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>nul
cd /d %~dp0
cl /nologo /O2 /std:c11 05a_lift.c /Fe05a_lift.exe /Fo05a_lift.obj || exit /b 1
