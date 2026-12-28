@echo off
rem Builds the wheel, with no patch to either source.
rem
rem   build.cmd SOURCES WORK PYTHON
rem
rem SOURCES is what fetch_sources.py made. WORK is a folder that isn't there yet; the wheel is written
rem to WORK\wheel. PYTHON is a CPython 3.12 for 64-bit Windows with requirements.txt installed. Visual
rem Studio 2022 brings the compiler, CMake and Ninja. ctranslate2.dll names WORK in it, so give a
rem folder whose name may be read by everyone.
setlocal
if "%~3"=="" echo usage: build.cmd SOURCES WORK PYTHON& exit /b 1
set "HERE=%~dp0"
set "SOURCES=%~f1"
set "WORK=%~f2"
set "PYTHON=%~f3"
if exist "%WORK%" echo %WORK% is there already: name a folder that isn't, for a clean build& exit /b 1

rem The wheel's build tag, which tells it from PyPI's wheel of the same version. Raise its number when
rem the same version is built another way.
set "BUILD_TAG=1onednn"

rem 14.44 is the last toolset of Visual Studio 2022. Whoever loads the DLL needs a Visual C++
rem redistributable at least as new as the tools it was built with.
set "VS="
set "PATH=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer;%PATH%"
for /f "usebackq delims=" %%i in (`vswhere -products * -version "[17.0,18.0)" -latest -property installationPath`) do set "VS=%%i"
if not defined VS echo Visual Studio 2022 isn't installed& exit /b 1
call "%VS%\VC\Auxiliary\Build\vcvars64.bat" -vcvars_ver=14.44 || exit /b 1
set "PATH=%VS%\Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin;%VS%\Common7\IDE\CommonExtensions\Microsoft\CMake\Ninja;%PATH%"
where cmake || exit /b 1
where ninja || exit /b 1

rem /Brepro leaves the time of the build out of what is written, so two builds can be compared.
set "CL=/Brepro"
set "LINK=/Brepro"
set COMMON=-G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=cl -DCMAKE_CXX_COMPILER=cl -DCMAKE_POLICY_VERSION_MINIMUM=3.5
if not defined JOBS set "JOBS=%NUMBER_OF_PROCESSORS%"

rem oneDNN with the options of CTranslate2's own prepare_build_environment_windows.sh.
cmake -S "%SOURCES%\oneDNN" -B "%WORK%\onednn-build" %COMMON% -DCMAKE_INSTALL_PREFIX="%WORK%\onednn" ^
  -DONEDNN_LIBRARY_TYPE=STATIC -DONEDNN_BUILD_EXAMPLES=OFF -DONEDNN_BUILD_TESTS=OFF ^
  -DONEDNN_ENABLE_WORKLOAD=INFERENCE -DONEDNN_ENABLE_PRIMITIVE="CONVOLUTION;REORDER" ^
  -DONEDNN_BUILD_GRAPH=OFF || exit /b 2
cmake --build "%WORK%\onednn-build" --target install --parallel %JOBS% || exit /b 2

rem COMP is the compiler's own OpenMP, vcomp140.dll of the Visual C++ runtime.
cmake -S "%SOURCES%\CTranslate2" -B "%WORK%\build" %COMMON% -DCMAKE_INSTALL_PREFIX="%WORK%\install" ^
  -DCMAKE_PREFIX_PATH="%WORK%\onednn" -DBUILD_CLI=OFF -DWITH_MKL=OFF -DWITH_CUDA=OFF ^
  -DWITH_DNNL=ON -DOPENMP_RUNTIME=COMP || exit /b 3
cmake --build "%WORK%\build" --target install --parallel %JOBS% || exit /b 3

xcopy /e /i /q "%SOURCES%\CTranslate2\python" "%WORK%\python" >nul || exit /b 4
copy "%SOURCES%\CTranslate2\README.md" "%WORK%\python\" >nul || exit /b 4
copy "%WORK%\install\bin\ctranslate2.dll" "%WORK%\python\ctranslate2\" >nul || exit /b 4
"%PYTHON%" "%HERE%licences.py" "%SOURCES%" "%WORK%\python" || exit /b 4
set "CTRANSLATE2_ROOT=%WORK%\install"
set DISTUTILS_USE_SDK=1
set MSSdk=1
rem The time written into the wheel's zip: a fixed one, so that it isn't the build's.
set SOURCE_DATE_EPOCH=1763795699
cd /d "%WORK%\python" || exit /b 4
"%PYTHON%" setup.py -q bdist_wheel --build-number %BUILD_TAG% -d "%WORK%\wheel" || exit /b 4
dir /b "%WORK%\wheel"
