@echo off
rem build.cmd [program ...]   Windows, MSVC (Visual Studio 2022 or its Build Tools, C++ workload).
rem Run from an "x64 Native Tools Command Prompt for VS 2022", or call vcvars64.bat first.
rem Builds every program (or the ones named) into bin\ (or %BIN% if set), with the compiler line every run used.
rem To run the drivers and scripts as they ran: set BIN=DIR\runs\bin, where DIR is the folder unpack.py wrote.
setlocal
cd /d "%~dp0"
where cl >nul 2>nul || (echo cl.exe not found: open an x64 Native Tools Command Prompt, or call vcvars64.bat & exit /b 1)
if "%BIN%"=="" set BIN=bin
if not exist "%BIN%" mkdir "%BIN%"
set PROGS=%*
if "%PROGS%"=="" set PROGS=fivecheck_ctl fivecheck_classes fivecheck_configs r4k3 k3b_b k3b_b_70a14d7 k3b_config k3b_explore k3b_known k3b_scan rv_r4 classify8
for %%p in (%PROGS%) do call :build %%p || exit /b 1
exit /b 0

:build
set SRC=
if "%1"=="fivecheck_ctl" set SRC=src\fivecheck_sieve_bff5505.cpp
if "%1"=="fivecheck_classes" set SRC=src\fivecheck_classes.cpp
if "%1"=="fivecheck_configs" set SRC=src\fivecheck_configs.cpp
if "%1"=="r4k3" set SRC=src\r4k3.cpp
if "%1"=="k3b_b" set SRC=src\k3b\k3b_b.cpp
if "%1"=="k3b_b_70a14d7" set SRC=src\k3b\k3b_b_70a14d7.cpp
if "%1"=="k3b_config" set SRC=src\k3b\k3b_config.cpp
if "%1"=="k3b_explore" set SRC=src\k3b\k3b_explore.cpp
if "%1"=="k3b_known" set SRC=src\k3b\k3b_known.cpp
if "%1"=="k3b_scan" set SRC=src\k3b\k3b_scan.cpp
if "%1"=="rv_r4" set SRC=review\rv_r4.cpp
if "%1"=="classify8" set SRC=src\classify8.cpp
if "%SRC%"=="" (echo unknown program %1 & exit /b 1)
echo %1
cl /nologo /O2 /openmp /EHsc /std:c++17 /arch:AVX2 %SRC% /Fe"%BIN%\%1.exe" /Fo"%BIN%\%1.obj" >"%BIN%\%1.buildlog" || (type "%BIN%\%1.buildlog" & exit /b 1)
rem the drivers and scripts call these two by the names of the frozen copies that ran
if "%1"=="r4k3" copy /y "%BIN%\r4k3.exe" "%BIN%\r4k3_v1.exe" >nul
if "%1"=="k3b_b" copy /y "%BIN%\k3b_b.exe" "%BIN%\k3b_run.exe" >nul
exit /b 0
