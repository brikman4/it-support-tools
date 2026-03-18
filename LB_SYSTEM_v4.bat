@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
title LB SYSTEM - Optimizador Windows PRO v4.0
color 0A

net session >nul 2>&1
if %errorLevel% NEQ 0 (
    color 0C & cls
    echo.
    echo  [ERROR] Ejecutar como ADMINISTRADOR.
    pause & exit /b 1
)

for /f "delims=" %%D in ('PowerShell -NoProfile -Command "Get-Date -Format yyyy-MM-dd"') do set "FECHA=%%D"
for /f "delims=" %%T in ('PowerShell -NoProfile -Command "Get-Date -Format HH-mm-ss"') do set "HORA=%%T"

set "LOGDIR=%USERPROFILE%\Desktop\Helpdesk_Logs"
if not exist "%LOGDIR%" mkdir "%LOGDIR%"
set "LOG=%LOGDIR%\LB_%FECHA%_%HORA%.txt"

echo ================================================ > "%LOG%"
echo  LB SYSTEM - Reporte v4.0 >> "%LOG%"
echo  Fecha: %FECHA%  Hora: %HORA% >> "%LOG%"
echo ================================================ >> "%LOG%"
echo. >> "%LOG%"

goto :inicio

:resultado
    if %~2 EQU 0 (
        echo      [OK] %~1
        echo [%HORA%] [OK] %~1 >> "%LOG%"
    ) else (
        echo      [FALLO] %~1
        echo [%HORA%] [FALLO] %~1 >> "%LOG%"
    )
    goto :eof

:banner
    cls & color 0A
    echo.
    echo   ██╗░░░░░░██████╗░░  ░██████╗██╗░░░██╗░██████╗███████╗███████╗███╗░░░███╗
    echo   ██║░░░░░░██╔══██╗  ██╔════╝╚██╗░██╔╝██╔════╝╚══██╔══╝██╔════╝████╗░████║
    echo   ██║░░░░░░██████╦╝  ╚█████╗░░╚████╔╝░╚█████╗░░░░██║░░░█████╗░░██╔████╔██║
    echo   ██║░░░░░░██╔══██╗  ░╚═══██╗░░╚██╔╝░░░╚═══██╗░░░██║░░░██╔══╝░░██║╚██╔╝██║
    echo   ███████╗██████╦╝  ██████╔╝░░░██║░░░██████╔╝░░░██║░░░███████╗██║░╚═╝░██║
    echo   ╚══════╝╚═════╝░  ╚═════╝░░░░╚═╝░░░╚═════╝░░░░╚═╝░░░╚══════╝╚═╝░░░░░╚═╝
    echo.
    echo   ==================================================================
    echo        Optimizador Windows 10 / 11  -  Helpdesk PRO v4.0
    echo   ==================================================================
    echo.
    goto :eof

:inicio
call :banner
echo   Cargando informacion del sistema...

for /f "tokens=2 delims==" %%I in ('wmic computersystem get name /value') do set "PC=%%I"
for /f "delims=" %%I in ('PowerShell -NoProfile -Command "(Get-CimInstance Win32_OperatingSystem).Caption"') do set "WIN=%%I"
for /f "delims=" %%I in ('PowerShell -NoProfile -Command "(Get-CimInstance Win32_OperatingSystem).BuildNumber"') do set "BUILD=%%I"
for /f "delims=" %%I in ('PowerShell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory/1GB,1)"') do set "RAM=%%I"
for /f "delims=" %%I in ('PowerShell -NoProfile -Command "[math]::Round((Get-PSDrive C).Free/1GB,1)"') do set "LIBRE=%%I"
for /f "delims=" %%I in ('PowerShell -NoProfile -Command "try{$d=(Get-PhysicalDisk|Where{$_.DeviceID -eq 0}).MediaType;if($d-eq''SSD''){''SSD''}else{''HDD''}}catch{''HDD''}"') do set "DISCO=%%I"

echo   +------------------------------------------------------------------+
echo   ^|  Equipo  : %PC%
echo   ^|  Usuario : %USERNAME%
echo   ^|  Windows : %WIN%
echo   ^|  Build: %BUILD%   RAM: %RAM% GB   Disco C: %LIBRE% GB libres ^(%DISCO%^)
echo   +------------------------------------------------------------------+
echo.

echo  Equipo: %PC% / Usuario: %USERNAME% >> "%LOG%"
echo  Windows: %WIN% Build: %BUILD% >> "%LOG%"
echo  RAM: %RAM% GB / Disco libre: %LIBRE% GB / Tipo: %DISCO% >> "%LOG%"
echo. >> "%LOG%"

:menu
call :banner
echo   +------------------------------------------------------------------+
echo   ^|                   MENU DE OPTIMIZACION                          ^|
echo   +------------------------------------------------------------------+
echo   ^|   [1]  Limpieza         -  Temp, papelera, disco                ^|
echo   ^|   [2]  Reparacion       -  SFC + DISM                           ^|
echo   ^|   [3]  Red              -  DNS, Winsock, TCP                    ^|
echo   ^|   [4]  Rendimiento      -  Energia, visual, startup             ^|
echo   ^|   [5]  Privacidad       -  Telemetria                           ^|
echo   ^|   [6]  Almacenamiento   -  Defrag HDD / TRIM SSD                ^|
echo   ^|   [7]  OPTIMIZACION COMPLETA  (todas las tareas)                ^|
echo   ^|   [8]  Salir                                                    ^|
echo   +------------------------------------------------------------------+
echo.
set "OPCION="
set /p "OPCION=   Ingresa una opcion [1-8]: "

if "!OPCION!"=="1" ( set "MODO=SIMPLE" & goto :limpieza )
if "!OPCION!"=="2" ( set "MODO=SIMPLE" & goto :reparacion )
if "!OPCION!"=="3" ( set "MODO=SIMPLE" & goto :red )
if "!OPCION!"=="4" ( set "MODO=SIMPLE" & goto :rendimiento )
if "!OPCION!"=="5" ( set "MODO=SIMPLE" & goto :privacidad )
if "!OPCION!"=="6" ( set "MODO=SIMPLE" & goto :almacenamiento )
if "!OPCION!"=="7" ( set "MODO=TODO"   & goto :limpieza )
if "!OPCION!"=="8" goto :salir
echo   [!] Opcion invalida.
timeout /t 2 >nul
goto :menu

:limpieza
call :banner
echo   *** [1/6] LIMPIEZA ***
echo   ================================================================
echo [1/6 - LIMPIEZA] >> "%LOG%"
echo   - Archivos temporales...
del /s /f /q "%temp%\*.*" >nul 2>&1
rd /s /q "%temp%" >nul 2>&1
md "%temp%" >nul 2>&1
del /s /f /q "C:\Windows\Temp\*.*" >nul 2>&1
call :resultado "Archivos temporales eliminados" 0
echo   - Papelera de Reciclaje...
PowerShell -NoProfile -Command "Clear-RecycleBin -Force -ErrorAction SilentlyContinue"
call :resultado "Papelera vaciada" 0
echo   - Liberador de espacio...
cleanmgr /sagerun:1 >nul 2>&1
call :resultado "Liberador de disco ejecutado" %errorlevel%
if "!MODO!"=="TODO" goto :reparacion
goto :fin_tarea

:reparacion
call :banner
echo   *** [2/6] REPARACION DEL SISTEMA ***
echo   ================================================================
echo [2/6 - REPARACION] >> "%LOG%"
echo   - SFC - Verificando archivos del sistema...
echo     Esto puede tardar varios minutos, por favor espera...
sfc /scannow >> "%LOG%" 2>&1
call :resultado "SFC completado" %errorlevel%
echo   - DISM - Reparando imagen de Windows...
echo     Esto puede tardar varios minutos, por favor espera...
DISM /Online /Cleanup-Image /RestoreHealth >> "%LOG%" 2>&1
call :resultado "DISM completado" %errorlevel%
if "!MODO!"=="TODO" goto :red
goto :fin_tarea

:red
call :banner
echo   *** [3/6] RED ***
echo   ================================================================
echo [3/6 - RED] >> "%LOG%"
echo   - Limpiando cache DNS...
ipconfig /flushdns >nul 2>&1
call :resultado "Cache DNS limpiada" %errorlevel%
echo   - Reiniciando Winsock y TCP/IP...
netsh winsock reset >nul 2>&1
netsh int ip reset >nul 2>&1
call :resultado "Winsock y TCP/IP reiniciados" %errorlevel%
if "!MODO!"=="TODO" goto :rendimiento
goto :fin_tarea

:rendimiento
call :banner
echo   *** [4/6] RENDIMIENTO ***
echo   ================================================================
echo [4/6 - RENDIMIENTO] >> "%LOG%"
echo   - Plan de energia Alto Rendimiento...
powercfg /setactive 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c >nul 2>&1
call :resultado "Plan de energia Alto Rendimiento activado" %errorlevel%
echo   - Efectos visuales...
reg add "HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\VisualEffects" /v VisualFXSetting /t REG_DWORD /d 2 /f >nul 2>&1
call :resultado "Efectos visuales optimizados" %errorlevel%
echo   - Inicio rapido...
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Power" /v HiberbootEnabled /t REG_DWORD /d 1 /f >nul 2>&1
call :resultado "Inicio rapido habilitado" %errorlevel%
if "!MODO!"=="TODO" goto :privacidad
goto :fin_tarea

:privacidad
call :banner
echo   *** [5/6] PRIVACIDAD / TELEMETRIA ***
echo   ================================================================
echo [5/6 - PRIVACIDAD] >> "%LOG%"
echo   - Reduciendo telemetria...
sc config DiagTrack start= disabled >nul 2>&1
sc stop DiagTrack >nul 2>&1
reg add "HKLM\SOFTWARE\Policies\Microsoft\Windows\DataCollection" /v AllowTelemetry /t REG_DWORD /d 0 /f >nul 2>&1
call :resultado "Telemetria reducida" %errorlevel%
if "!MODO!"=="TODO" goto :almacenamiento
goto :fin_tarea

:almacenamiento
call :banner
echo   *** [6/6] ALMACENAMIENTO ***
echo   ================================================================
echo [6/6 - ALMACENAMIENTO] >> "%LOG%"
if /i "!DISCO!"=="SSD" (
    echo   - SSD detectado - Ejecutando TRIM...
    PowerShell -NoProfile -Command "Optimize-Volume -DriveLetter C -ReTrim -Verbose" >> "%LOG%" 2>&1
    call :resultado "TRIM ejecutado en SSD" %errorlevel%
) else (
    echo   - HDD detectado - Ejecutando Desfragmentacion...
    defrag C: /U /V >> "%LOG%" 2>&1
    call :resultado "Desfragmentacion completada" %errorlevel%
)
if "!MODO!"=="TODO" goto :fin_todo
goto :fin_tarea

:fin_todo
for /f "delims=" %%I in ('PowerShell -NoProfile -Command "[math]::Round((Get-PSDrive C).Free/1GB,1)"') do set "LIBRE_POST=%%I"
call :banner
echo   ================================================================
echo        OPTIMIZACION COMPLETA FINALIZADA
echo   ================================================================
echo.
echo   Espacio libre antes  :  %LIBRE% GB
echo   Espacio libre ahora  :  !LIBRE_POST! GB
echo   Log en: Desktop\Helpdesk_Logs\
echo.
echo   Reinicia el equipo para aplicar todos los cambios.
echo   ================================================================
echo. >> "%LOG%"
echo ================================================ >> "%LOG%"
echo  OPTIMIZACION COMPLETA FINALIZADA >> "%LOG%"
echo  Espacio antes: %LIBRE% GB / Despues: !LIBRE_POST! GB >> "%LOG%"
echo ================================================ >> "%LOG%"
echo.
echo   Presiona cualquier tecla para abrir el log...
pause >nul
start "" "%LOG%"
goto :salir

:fin_tarea
echo.
echo   ================================================================
echo   Tarea completada. Log: Desktop\Helpdesk_Logs\
echo   ================================================================
echo.
echo   [1] Volver al menu    [2] Salir y abrir log
set "V="
set /p "V=   Opcion: "
if "!V!"=="1" goto :menu
start "" "%LOG%"
goto :salir

:salir
call :banner
echo   Gracias por usar LB SYSTEM.
echo   Recorda reiniciar el equipo para aplicar todos los cambios.
echo.
pause
exit /b 0
