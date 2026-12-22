@echo off
rem build.cmd <source name without .cpp>   MSVC, from inside this folder (codegen depends on the name and path given)
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>nul
cd /d %~dp0
cl /nologo /O2 /arch:AVX2 /EHsc %1.cpp /Fe:%1.exe
