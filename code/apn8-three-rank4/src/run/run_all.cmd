@echo off
rem r3a search A over all seven orbits (apn/r3-classify.md); resumable: each run skips tasks with a complete done line
runs\bin\r3a.exe run 0 0 0 runs\r3\a\tasks_0_0_0.txt runs\r3\a\out_0_0_0.txt
runs\bin\r3a.exe run 0 0 1 runs\r3\a\tasks_0_0_1.txt runs\r3\a\out_0_0_1.txt
runs\bin\r3a.exe run 0 0 6 runs\r3\a\tasks_0_0_6.txt runs\r3\a\out_0_0_6.txt
runs\bin\r3a.exe run 0 6 9 runs\r3\a\tasks_0_6_9.txt runs\r3\a\out_0_6_9.txt
runs\bin\r3a.exe run 0 1 6 runs\r3\a\tasks_0_1_6.txt runs\r3\a\out_0_1_6.txt
runs\bin\r3a.exe run 0 1 2 runs\r3\a\tasks_0_1_2.txt runs\r3\a\out_0_1_2.txt
runs\bin\r3a.exe run 0 1 12 runs\r3\a\tasks_0_1_12.txt runs\r3\a\out_0_1_12.txt
echo R3ADONE
