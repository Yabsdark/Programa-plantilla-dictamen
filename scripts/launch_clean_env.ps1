param(
    [string]$Exe = "Dictamen.exe"
)

$ErrorActionPreference = "Stop"
$Dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PathExe = Join-Path $Dir $Exe

# Limpia variables que pueden interferir con PyInstaller
$keys = @(
  "PYTHONHOME",
  "PYTHONPATH",
  "PYTHONNOUSERSITE",
  "PYTHONUSERBASE",
  "TCL_LIBRARY",
  "TK_LIBRARY"
)
foreach ($k in $keys) {
  Remove-Item "Env:$k" -ErrorAction SilentlyContinue
}

if (!(Test-Path $PathExe)) {
  throw "No se encontró el ejecutable: $PathExe"
}

Start-Process -FilePath $PathExe -WorkingDirectory $Dir
