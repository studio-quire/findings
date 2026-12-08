@echo off
rem r3b_run.cmd <threads>: search B for three rank-4 components (r3-check.md section 9), Claude Opus 5.5.
rem 1. the controls of every class (r3b_ctl.exe); the job stops if one fails.
rem 2. the search, class by class (r3b_run.exe), in increasing order of estimated cost.
rem Both are resumable: a finished control file is kept, and a class's output skips finished nodes (DONE: skip all).
rem Binaries: frozen builds of r3b_control.cpp and r3b_search.cpp (r3-check.md section 9 names the commit).
cd /d %~dp0..
for %%c in (0 1 2 3 4 5 6) do (
  if not exist runs\r3b\control-%%c.txt (
    runs\bin\r3b_ctl.exe %%c runs\r3b\known-keys.txt runs\r3b\control-%%c.part %1 --noreduce 1 --refpath
    if errorlevel 1 (echo CONTROLS FAILED class %%c & exit /b 2)
    move /y runs\r3b\control-%%c.part runs\r3b\control-%%c.txt >nul
  )
)
for %%c in (0 2 1 3 4 5 6) do (
  runs\bin\r3b_run.exe %%c 0 1 %1 runs\r3b\run-%%c.txt
  if errorlevel 1 (echo SEARCH STOPPED class %%c & exit /b 1)
)
echo ALL CLASSES DONE
