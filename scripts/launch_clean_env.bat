@echo off
setlocal
REM Limpia variables que pueden romper el intérprete embebido de PyInstaller
set "PYTHONHOME="
set "PYTHONPATH="
set "PYTHONNOUSERSITE="
set "PYTHONUSERBASE="
set "TCL_LIBRARY="
set "TK_LIBRARY="

REM Ejecuta el EXE ubicado en la misma carpeta que este .bat (o ajusta el nombre)
set "DIR=%~dp0"
if exist "%DIR%Dictamen.exe" (
  start "Dictamen" /D "%DIR%" "%DIR%Dictamen.exe"
) else (
  echo No se encontro "%DIR%Dictamen.exe".
  echo Copia este .bat junto al Dictamen.exe o ajusta el nombre.
  pause
)
endlocal
