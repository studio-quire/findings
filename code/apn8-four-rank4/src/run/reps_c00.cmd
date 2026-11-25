@echo off
rem Gamma-orbit representatives of the third class of four solids (|Gamma| = 288), which the control and r4_classify skipped.
runs\bin\fivecheck_classes.exe reps 4 0 || exit /b 1
runs\bin\fivecheck_classes.exe replist 4 0 || exit /b 1
