@echo off
echo == 0 0 0
runs\bin\r3a.exe plantcheck 0 0 0 runs\r3\a\tasks_0_0_0.txt runs\r3\a\known_rep.txt
echo == 0 0 1
runs\bin\r3a.exe plantcheck 0 0 1 runs\r3\a\tasks_0_0_1.txt runs\r3\a\known_rep.txt
echo == 0 0 6
runs\bin\r3a.exe plantcheck 0 0 6 runs\r3\a\tasks_0_0_6.txt runs\r3\a\known_rep.txt
echo == 0 1 2
runs\bin\r3a.exe plantcheck 0 1 2 runs\r3\a\tasks_0_1_2.txt runs\r3\a\known_rep.txt
echo == 0 1 6
runs\bin\r3a.exe plantcheck 0 1 6 runs\r3\a\tasks_0_1_6.txt runs\r3\a\known_rep.txt
echo == 0 6 9
runs\bin\r3a.exe plantcheck 0 6 9 runs\r3\a\tasks_0_6_9.txt runs\r3\a\known_rep.txt
