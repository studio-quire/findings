@echo off
rem k3b_run.cmd <nslices> <slice> <threads>: one slice of the real search B (resumable: finished level-1 nodes are skipped)
rem uses runs\bin\k3b_run.exe, a frozen copy of k3b_b.exe, so the source can be rebuilt while the run goes on
cd /d %~dp0..
runs\bin\k3b_run.exe real --slices %1 --slice %2 --threads %3 --out runs\k3b\real-%1-%2.txt
