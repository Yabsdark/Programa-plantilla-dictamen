# Build del ejecutable (Windows)

## Requisitos
- Windows 10/11
- Python en `.venv` (ya existe en este proyecto)

## Build (recomendado: carpeta portable)
En PowerShell, desde la raíz del proyecto:

- `scripts\build_exe.ps1`

Salida:
- `dist\Dictamen\Dictamen.exe`
- `dist\Dictamen\_internal\...`

Para **producción**, distribuye **toda** la carpeta `dist\Dictamen\` (no solo el `.exe`).

## Build (opcional: un solo archivo)
- `scripts\build_exe.ps1 -OneFile`

Salida:
- `dist\Dictamen.exe`

> Nota: `--onefile` suele iniciar más lento porque extrae a una carpeta temporal.

## Probar el ejecutable
- Ejecuta el `.exe` y valida que abre la ventana.
- Prueba leer un Excel real y guardar los cambios.

## Si Windows SmartScreen bloquea
Es normal en ejecutables sin firma. Para entorno empresarial, lo ideal es firmar el `.exe` con un certificado (Code Signing).

## Solución a: "Failed to load Python DLL ...\_internal\python312.dll"
Este error casi siempre pasa por una de estas causas:

1) Se copió **solo el `.exe`** y no la carpeta `_internal`.
	- Solución: copia/entrega **toda** la carpeta `dist\Dictamen\` tal cual.
	- Debe quedar así (misma carpeta):
	  - `Dictamen.exe`
	  - `_internal\python312.dll`

2) Antivirus/EDR (seguridad del servidor) bloqueó o puso en cuarentena `python312.dll` u otra DLL.
	- Solución: revisar cuarentena/eventos del antivirus y agregar excepción para la carpeta.

3) Se renombró/movió `_internal` o se ejecuta desde una ruta donde faltan permisos.
	- Solución: no renombres `_internal` y ejecuta desde una carpeta local con permisos de lectura/escritura.

## Solución a: "Failed to start embedded python interpreter!"
Si ya existe `_internal\python312.dll` y sale este mensaje, normalmente es por:

1) Variables de entorno del servidor interfiriendo (`PYTHONHOME`, `PYTHONPATH`, `TCL_LIBRARY`, `TK_LIBRARY`).
   - Solución: este proyecto ya incluye un runtime-hook que las limpia al arrancar.
   - Rebuild y vuelve a desplegar con los scripts de `scripts\build_exe.ps1`.

2) Incompatibilidad de versión de Windows Server con Python 3.12.
   - Solución: si el servidor es viejo (ej. Server 2012/2012 R2), compila con una versión de Python soportada por ese OS (p. ej. Python 3.10/3.11) y vuelve a generar el `.exe`.

3) Antivirus/EDR bloqueando DLLs internas o ejecución desde ruta restringida.
   - Solución: probar en una carpeta local simple (ej. `C:\Apps\Dictamen\`) y revisar cuarentena/excepciones.

### Alternativa sin recompilar (workaround rápido)
Si necesitas probar en el servidor sin volver a compilar, usa un launcher que limpia variables de entorno antes de abrir el `.exe`:
- Copia `scripts\\launch_clean_env.bat` junto a `Dictamen.exe` en el servidor.
- Ejecuta `launch_clean_env.bat` (no `Dictamen.exe` directamente).

Esto evita que variables como `PYTHONHOME`/`PYTHONPATH` del servidor rompan el arranque.

### Build de diagnóstico (con consola)
Si necesitas ver el error real en texto (muy útil en servidores):
- `scripts\build_exe.ps1 -Console`

Esto genera un `.exe` con consola para que puedas ver el traceback/mensaje exacto.
