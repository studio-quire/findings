@echo off
rem p440b_build.cmd <source name without .cpp>: builds runs\shittu\p440b\bin\<name>.exe (MSVC 2022)
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>nul
cd /d %~dp0
if not exist ..\runs\shittu\p440b\bin mkdir ..\runs\shittu\p440b\bin
cl /nologo /O2 /EHsc /std:c++17 /arch:AVX2 %1.cpp /Fe..\runs\shittu\p440b\bin\%1.exe /Fo..\runs\shittu\p440b\bin\%1.obj || exit /b 1
