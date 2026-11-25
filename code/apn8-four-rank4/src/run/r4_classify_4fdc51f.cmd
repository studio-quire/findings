@echo off
rem The full r = 4 classification, five-check.md section 6's remainder: every Gamma-orbit representative of both classes
rem of four solids, class 2 (326; the control's 88 in list order are done) then class 1 (5,477). runList skips a
rem representative whose output ends in DONE, so a kill or a cancel loses only the ones in progress: resubmit as is.
rem Same binary as the control (runs/bin/fivecheck_ctl.exe, built 2026-11-06 03:18, sha256 7a066bba6cc6ef81...).
rem The runner's standing CPU filler (notes/work.md): cancel it when its slot is wanted, resubmit after.
set OMP_NUM_THREADS=16
if not exist runs\check5\c4c02 mkdir runs\check5\c4c02
runs\bin\fivecheck_ctl.exe list 4 2 runs/check5/reps_r4_c02.txt runs/check5/c4c02 pivot || exit /b 1
echo CLASS2DONE
if not exist runs\check5\c4c01 mkdir runs\check5\c4c01
runs\bin\fivecheck_ctl.exe list 4 1 runs/check5/reps_r4_c01.txt runs/check5/c4c01 pivot || exit /b 1
echo ALLDONE
