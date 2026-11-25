@echo off
rem k3b_cmp.cmd: optimized search vs reference on a few real first-level nodes
cd /d %~dp0..
for %%f in (4200 3000 2000) do (
  runs\bin\k3b_b.exe real --from %%f --sample 2 --threads 2 --out runs\k3b\cmp2-b-%%f.txt
  runs\bin\k3b_b.exe real --from %%f --sample 2 --threads 2 --ref --out runs\k3b\cmp2-ref-%%f.txt
)
