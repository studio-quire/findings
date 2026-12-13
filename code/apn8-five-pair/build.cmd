@echo off
rem build.cmd   Windows, MSVC (Visual Studio 2022 or its Build Tools, C++ workload).
rem Run it in the folder that unpack.py wrote (it copies this file there), from an "x64 Native Tools Command Prompt
rem for VS 2022" or after calling vcvars64.bat. Builds every program where it ran from, with the compiler line it ran
rem with, each compiled from inside its own folder by its bare file name, as the builds that ran were (the scripts
rem beside the sources, apn\build.cmd, b.cmd and the others, are those builds as they were):
rem   runs\bin\           od_census, shittu_dim6_enum, shittu_dim6_cols (apn\build.cmd)
rem   runs\consult\fable1 core (b.cmd)
rem   runs\papers\shittu\checks  the helper's p530, complete530, census (build_omp.cmd), firstside5 (build.cmd)
rem   runs\review-shittu\dim6    the review's rv_enum, rv_cols
rem   runs\bin\           shittu440g, the (4,4,0) search, as runs\shittu\p440\build.cmd built it (its object file
rem                       goes to runs\shittu\p440\)
rem   runs\shittu\p440b\bin      the second (4,4,0) search, p440b_search (copied to p440b_search_run, the name the
rem                              run's binary had), and its slow version p440b_ref (apn\p440b_build.cmd)
rem   runs\shittu\p440sat\bin    p440sat_sides, p440sat_pscan (apn\p440sat_build.cmd); drat-trim, which the SAT
rem                              pilot's certificates need, is fetched and built by bash apn/p440sat_drattrim.sh
rem   runs\shittu\patched        the changed copies of the release's 05a: they need the release's case_b_830.h
rem                              beside them (unpack.py DIR --release PATH puts it there)
rem The review's own copies of 05a (runs\review-shittu\mail) are made by its apply_mail_patch.py first (README.md,
rem Reproducing), then built by the build.cmd in that folder.
setlocal
cd /d "%~dp0"
where cl >nul 2>nul || (echo cl.exe not found: open an x64 Native Tools Command Prompt, or call vcvars64.bat & exit /b 1)
if not exist runs\bin mkdir runs\bin

pushd apn
cl /nologo /O2 /openmp /EHsc /std:c++17 /arch:AVX2 od_census.cpp /Fe..\runs\bin\od_census.exe /Fo..\runs\bin\od_census_ || goto :fail
cl /nologo /O2 /openmp /EHsc /std:c++17 /arch:AVX2 shittu_dim6_enum.cpp /Fe..\runs\bin\shittu_dim6_enum.exe /Fo..\runs\bin\shittu_dim6_enum_ || goto :fail
cl /nologo /O2 /openmp /EHsc /std:c++17 /arch:AVX2 shittu_dim6_cols.cpp /Fe..\runs\bin\shittu_dim6_cols.exe /Fo..\runs\bin\shittu_dim6_cols_ || goto :fail
popd

pushd runs\consult\fable1
cl /nologo /O2 /EHsc /std:c++17 /arch:AVX2 core.cpp /Fecore.exe /Focore_ || goto :fail
popd

pushd runs\papers\shittu\checks
cl /nologo /O2 /openmp /EHsc /std:c++17 p530.cpp /Fep530.exe /Fop530.obj || goto :fail
cl /nologo /O2 /openmp /EHsc /std:c++17 complete530.cpp /Fecomplete530.exe /Focomplete530.obj || goto :fail
cl /nologo /O2 /openmp /EHsc /std:c++17 census.cpp /Fecensus.exe /Focensus.obj || goto :fail
cl /nologo /O2 /EHsc /std:c++17 firstside5.cpp /Fefirstside5.exe /Fofirstside5.obj || goto :fail
popd

pushd runs\review-shittu\dim6
cl /nologo /O2 /EHsc /std:c++17 /arch:AVX2 rv_enum.cpp /Ferv_enum.exe /Forv_enum_ || goto :fail
cl /nologo /O2 /EHsc /std:c++17 /arch:AVX2 rv_cols.cpp /Ferv_cols.exe /Forv_cols_ || goto :fail
popd

if not exist runs\shittu\p440b\bin mkdir runs\shittu\p440b\bin
if not exist runs\shittu\p440sat\bin mkdir runs\shittu\p440sat\bin
pushd apn
cl /nologo /O2 /arch:AVX2 /EHsc /std:c++17 /Fo..\runs\shittu\p440\ /Fe..\runs\bin\shittu440g.exe shittu440.cpp || goto :fail
cl /nologo /O2 /EHsc /std:c++17 /arch:AVX2 p440b_search.cpp /Fe..\runs\shittu\p440b\bin\p440b_search.exe /Fo..\runs\shittu\p440b\bin\p440b_search.obj || goto :fail
copy /y ..\runs\shittu\p440b\bin\p440b_search.exe ..\runs\shittu\p440b\bin\p440b_search_run.exe >nul || goto :fail
cl /nologo /O2 /EHsc /std:c++17 /arch:AVX2 p440b_ref.cpp /Fe..\runs\shittu\p440b\bin\p440b_ref.exe /Fo..\runs\shittu\p440b\bin\p440b_ref.obj || goto :fail
cl /nologo /O2 /EHsc /std:c++17 /arch:AVX2 p440sat_sides.cpp /Fe..\runs\shittu\p440sat\bin\p440sat_sides.exe /Fo..\runs\shittu\p440sat\bin\p440sat_sides.obj || goto :fail
cl /nologo /O2 /EHsc /std:c++17 /arch:AVX2 p440sat_pscan.cpp /Fe..\runs\shittu\p440sat\bin\p440sat_pscan.exe /Fo..\runs\shittu\p440sat\bin\p440sat_pscan.obj || goto :fail
popd

if not exist runs\shittu\patched\case_b_830.h (
  echo runs\shittu\patched\case_b_830.h is missing: the changed copies of 05a need the release ^(unpack.py DIR --release PATH^)
  goto :done
)
pushd runs\shittu\patched
cl /nologo /O2 /std:c11 05a_lift.c /Fe05a_lift.exe /Fo05a_lift.obj || goto :fail
cl /nologo /O2 /std:c11 05a_fixed.c /Fe05a_fixed.exe /Fo05a_fixed.obj || goto :fail
popd

:done
echo built
exit /b 0

:fail
popd
echo build failed
exit /b 1
