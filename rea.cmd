@echo off
rem rea-video com o ambiente do estudio (modelos e dados no F:)
set "REA_VIDEO_HOME=%~dp0.programas\rea-dados"
set "REA_VIDEO_MODELS=%~dp0.programas\rea-dados\modelos"
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
"%~dp0.programas\rea-venv\Scripts\rea-video.exe" %*
