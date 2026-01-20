param(
    [switch]$OneFile,
    [switch]$Console,
    [switch]$DebugAll,
    [string]$Name = "Dictamen"
)

$ErrorActionPreference = "Stop"

$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..") ).Path
$Python = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
$Entry = Join-Path $ProjectRoot "src\app.py"
$RuntimeHook = Join-Path $ProjectRoot "scripts\pyinstaller_runtime_hook.py"

if (!(Test-Path $Python)) {
    throw "No se encontró el venv en '$Python'. Crea/activa el entorno en '.venv' primero."
}
if (!(Test-Path $Entry)) {
    throw "No se encontró el punto de entrada en '$Entry'."
}
if (!(Test-Path $RuntimeHook)) {
    throw "No se encontró el runtime hook en '$RuntimeHook'."
}

Write-Host "Usando Python: $Python"

# Limpieza (evita artefactos viejos)
Remove-Item -Recurse -Force (Join-Path $ProjectRoot "build") -ErrorAction SilentlyContinue
Remove-Item -Recurse -Force (Join-Path $ProjectRoot "dist") -ErrorAction SilentlyContinue
Remove-Item -Force (Join-Path $ProjectRoot "$Name.spec") -ErrorAction SilentlyContinue

# Dependencias
& $Python -m pip install --upgrade pip
& $Python -m pip install -r (Join-Path $ProjectRoot "requirements.txt")
& $Python -m pip install pyinstaller

$Args = @(
    "--noconfirm",
    "--clean",
    "--name", $Name,
    "--runtime-hook", $RuntimeHook,
    "--collect-all", "pandas",
    "--collect-all", "openpyxl",
    "--paths", $ProjectRoot
)

if (-not $Console) {
    # GUI (sin consola)
    $Args += "--noconsole"
}

if ($OneFile) {
    $Args += "--onefile"
}

if ($DebugAll) {
    # Abre consola y habilita logs detallados del bootloader.
    # Útil cuando el servidor solo muestra popups genéricos.
    $Console = $true
    $Args += "--debug=all"
}

$Args += $Entry

Write-Host "Construyendo..."
& $Python -m PyInstaller @Args

$OutExe = if ($OneFile) {
    Join-Path $ProjectRoot ("dist\\$Name.exe")
} else {
    Join-Path $ProjectRoot ("dist\\$Name\\$Name.exe")
}

Write-Host "Listo. Ejecutable en: $OutExe"
