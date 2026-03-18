# LB SYSTEM - Optimizador Windows 10/11

Herramienta de optimización y mantenimiento para Windows 10 y 11, desarrollada en Batch y PowerShell. Pensada para uso en soporte técnico helpdesk nivel 1/2.

\---

## ⚙️ ¿Qué hace?

El script presenta un menú interactivo con 6 módulos de optimización:

|#|Módulo|Descripción|
|-|-|-|
|1|**Limpieza**|Elimina archivos temporales, vacía la papelera y ejecuta el liberador de espacio|
|2|**Reparación**|Verifica y repara archivos del sistema con SFC y DISM|
|3|**Red**|Limpia caché DNS y resetea Winsock / TCP-IP|
|4|**Rendimiento**|Activa el plan de energía Alto Rendimiento, optimiza efectos visuales e inicio rápido|
|5|**Privacidad**|Deshabilita el servicio de telemetría de Windows (DiagTrack)|
|6|**Almacenamiento**|Detecta SSD o HDD y ejecuta TRIM o Desfragmentación según corresponda|
|7|**Completo**|Ejecuta todos los módulos en orden|

\---

## 📋 Características

* Menú interactivo numerado
* Detección automática de SSD / HDD
* Info del sistema al iniciar (equipo, usuario, Windows, RAM, disco)
* Log automático con timestamp guardado en `Desktop\\\\Helpdesk\\\_Logs\\\\`
* Cada tarea reporta `\\\[OK]` o `\\\[FALLO]` en pantalla y en el log
* Compatible con Windows 10 y Windows 11
* Usa PowerShell moderno (`Get-CimInstance`) en vez de WMIC deprecado

\---

## 🚀 Cómo usar

1. Descargá `LB\\\_SYSTEM\\\_v4.bat`
2. Clic derecho → **Ejecutar como administrador**
3. Elegí una opción del menú
4. El log se guarda automáticamente en el Escritorio

> ⚠️ \\\*\\\*Debe ejecutarse como administrador.\\\*\\\* Sin privilegios elevados el script no arranca.

\---

## 📁 Log generado

Cada ejecución genera un archivo `.txt` en:

```
C:\\\\Users\\\\<usuario>\\\\Desktop\\\\Helpdesk\\\_Logs\\\\LB\\\_YYYY-MM-DD\\\_HH-MM-SS.txt
```

Ejemplo de contenido:

```
================================================
 LB SYSTEM - Reporte v4.0
 Fecha: 2026-03-18  Hora: 18-15-11
================================================

 Equipo: DESKTOP-XXX / Usuario: Usuario
 Windows: Microsoft Windows 11 Pro Build: 26200
 RAM: 16 GB / Disco libre: 62 GB / Tipo: SSD

\\\[1/6 - LIMPIEZA]
\\\[18-15-11] \\\[OK] Archivos temporales eliminados
\\\[18-15-11] \\\[OK] Papelera vaciada
\\\[18-15-11] \\\[OK] Liberador de disco ejecutado

\\\[2/6 - REPARACION]
\\\[18-15-11] \\\[OK] SFC completado
\\\[18-15-11] \\\[OK] DISM completado
...
```

\---

## 🛠️ Tecnologías

* `Batch Script (.bat)`
* `PowerShell` — Get-CimInstance, Get-PSDrive, Get-PhysicalDisk, Optimize-Volume, Clear-RecycleBin
* Herramientas nativas de Windows: `SFC`, `DISM`, `netsh`, `ipconfig`, `powercfg`, `defrag`, `cleanmgr`

\---

## 💼 Contexto

Script desarrollado como parte de mi preparación para roles de IT Helpdesk (N1/N2). El objetivo fue construir una herramienta real, con logging profesional, que pueda usar y explicar en un entorno laboral.

\---

## ⚠️ Aviso

* Probado en Windows 10 (22H2) y Windows 11 (23H2 / 26H2)
* Usar bajo tu propia responsabilidad en entornos de producción
* No modifica archivos de usuario ni desinstala software

\---

## 📌 Próximas mejoras

* Fix detección SSD/HDD por partición C: en vez de DeviceID
* Agregar módulo de reporte de hardware (GPU, temperatura)
* Versión en PowerShell puro

\---

*Desarrollado por LB System*

