@echo off
rem build.cmd [program ...]   Windows, MSVC (Visual Studio 2022 or its Build Tools, C++ workload).
rem Run from an "x64 Native Tools Command Prompt for VS 2022", or call vcvars64.bat first.
rem Builds every program (or the ones named) into bin\ (or %BIN% if set), with the compiler line every run used.
rem Each source is compiled from inside its own folder, by its bare file name, as the builds that ran were: MSVC's
rem code depends on the name the compiler is given (README, Builds).
rem To run the drivers and scripts as they ran: set BIN=DIR\runs\bin, where DIR is the folder unpack.py wrote.
setlocal
cd /d "%~dp0"
where cl >nul 2>nul || (echo cl.exe not found: open an x64 Native Tools Command Prompt, or call vcvars64.bat & exit /b 1)
if "%BIN%"=="" set BIN=bin
if not exist "%BIN%" mkdir "%BIN%"
for %%i in ("%BIN%") do set BIN=%%~fi
set PROGS=%*
if "%PROGS%"=="" set PROGS=r3a r3k r3b_config r3b_explore r3b_probe r3b_scan r3b_known r3b_control r3b_search r3b_test r3b_verify rv3_canon rv3_first scan_luts classify8
for %%p in (%PROGS%) do call :build %%p || exit /b 1
exit /b 0

:build
set DIR=
if "%1"=="r3a" set DIR=src
if "%1"=="r3k" set DIR=src
if "%1"=="classify8" set DIR=src
if "%1"=="r3b_config" set DIR=src\r3b
if "%1"=="r3b_explore" set DIR=src\r3b
if "%1"=="r3b_probe" set DIR=src\r3b
if "%1"=="r3b_scan" set DIR=src\r3b
if "%1"=="r3b_known" set DIR=src\r3b
if "%1"=="r3b_control" set DIR=src\r3b
if "%1"=="r3b_search" set DIR=src\r3b
if "%1"=="r3b_test" set DIR=src\r3b
if "%1"=="r3b_verify" set DIR=src\r3b
if "%1"=="rv3_canon" set DIR=review
if "%1"=="rv3_first" set DIR=review
if "%1"=="scan_luts" set DIR=src\outside
if "%DIR%"=="" (echo unknown program %1 & exit /b 1)
echo %1
pushd "%DIR%"
cl /nologo /O2 /openmp /EHsc /std:c++17 /arch:AVX2 %1.cpp /Fe"%BIN%\%1.exe" /Fo"%BIN%\%1.obj" >"%BIN%\%1.buildlog"
if errorlevel 1 (popd & type "%BIN%\%1.buildlog" & exit /b 1)
popd
rem the run's driver calls these two by the names of the frozen copies that ran
if "%1"=="r3b_control" copy /y "%BIN%\r3b_control.exe" "%BIN%\r3b_ctl.exe" >nul
if "%1"=="r3b_search" copy /y "%BIN%\r3b_search.exe" "%BIN%\r3b_run.exe" >nul
exit /b 0
