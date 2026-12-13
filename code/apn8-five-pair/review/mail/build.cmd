@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>nul
cd /d %~dp0
cl /nologo /O2 /std:c11 05a_mail.c /Fe05a_mail.exe /Fo05a_mail.obj || exit /b 1
cl /nologo /O2 /std:c11 05a_mail_v0.c /Fe05a_mail_v0.exe /Fo05a_mail_v0.obj || exit /b 1
