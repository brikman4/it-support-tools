# LB SYSTEM 🖥️

```
  ██╗░░░░░░██████╗░░  ░██████╗██╗░░░██╗░██████╗███████╗███████╗███╗░░░███╗
  ██║░░░░░░██╔══██╗  ██╔════╝╚██╗░██╔╝██╔════╝╚══██╔══╝██╔════╝████╗░████║
  ██║░░░░░░██████╦╝  ╚█████╗░░╚████╔╝░╚█████╗░░░░██║░░░█████╗░░██╔████╔██║
  ██║░░░░░░██╔══██╗  ░╚═══██╗░░╚██╔╝░░░╚═══██╗░░░██║░░░██╔══╝░░██║╚██╔╝██║
  ███████╗██████╦╝  ██████╔╝░░░██║░░░██████╔╝░░░██║░░░███████╗██║░╚═╝░██║
  ╚══════╝╚═════╝░  ╚═════╝░░░░╚═╝░░░╚═════╝░░░░╚═╝░░░╚══════╝╚═╝░░░░░╚═╝
```

> Conjunto de herramientas para helpdesk y automatización en Windows 10 / 11.

---

## Herramientas incluidas

### ⚡ LB_SYSTEM_v4.bat — Optimizador Windows PRO
Script de optimización y mantenimiento del sistema operativo. Requiere ejecutarse como **Administrador**.

| Opción | Descripción |
|--------|-------------|
| Limpieza | Elimina temporales, papelera y libera espacio en disco |
| Reparación | Ejecuta SFC y DISM para reparar archivos del sistema |
| Red | Limpia DNS, reinicia Winsock y TCP/IP |
| Rendimiento | Activa plan de energía, optimiza efectos visuales e inicio rápido |
| Privacidad | Reduce telemetría de Windows |
| Almacenamiento | TRIM automático para SSD o desfragmentación para HDD |
| Optimización completa | Ejecuta todas las tareas en secuencia |

Genera un **log automático** en `Desktop\Helpdesk_Logs\` con fecha y hora.

---

### 💾 Backup Manager v2.0 — backup_manager.py + iniciar_backup.bat
Sistema de backup automatizado sin necesidad de seleccionar archivos manualmente.

| Modo | Descripción |
|------|-------------|
| Carpetas | Copia carpetas predefinidas (Documentos, Escritorio, Imágenes) |
| Incremental | Solo copia archivos modificados desde el último backup |
| Extensiones | Busca y respalda archivos por tipo (.py, .docx, .pdf, etc.) |
| ZIP comprimido | Genera un `.zip` con fecha y muestra el ahorro de espacio |
| Restaurar | Lista backups disponibles y restaura el elegido |
| Limpiar viejos | Elimina backups anteriores a N días para liberar espacio |
| Programar | Registra una tarea automática en el Programador de Windows |
| Historial | Muestra los últimos 20 backups con fecha, tamaño y estado |

Requiere **Python 3.x** instalado con `Add Python to PATH` activado.

---

## Estructura del repositorio

```
LB-SYSTEM/
├── LB_SYSTEM_v4.bat       # Optimizador Windows (requiere Administrador)
├── iniciar_backup.bat     # Lanzador del Backup Manager
├── backup_manager.py      # Motor del Backup Manager (requiere Python)
├── backup_historial.json  # Generado automaticamente al usar el backup
└── README.md
```

---

## Requisitos

| Herramienta | Requisito |
|-------------|-----------|
| LB_SYSTEM_v4.bat | Windows 10 / 11 — Ejecutar como Administrador |
| Backup Manager | Windows 10 / 11 — Python 3.x con PATH configurado |

### Instalar Python
1. Descargar desde [python.org/downloads](https://www.python.org/downloads)
2. Durante la instalación marcar **"Add Python to PATH"**
3. No requiere instalar librerías adicionales

---

## Uso rápido

### Optimizador
```
Click derecho en LB_SYSTEM_v4.bat → Ejecutar como administrador
```

### Backup Manager
```
Doble click en iniciar_backup.bat
```
O desde terminal:
```bash
python backup_manager.py
```

### Configurar destino del backup
Abrir `backup_manager.py` y editar la sección `CONFIG`:
```python
CONFIG = {
    "destino": r"D:\Backups",   # <-- tu carpeta o disco externo
    "carpetas": [
        r"C:\Users\TuUsuario\Documents",
        r"C:\Users\TuUsuario\Desktop",
    ],
    "dias_retencion": 30,       # backups viejos se eliminan después de 30 días
}
```

---

## Próximas mejoras

- [ ] Backup a la nube (Google Drive / OneDrive)
- [ ] Notificaciones por email al finalizar
- [ ] Interfaz gráfica (GUI)
- [ ] Soporte multi-usuario

---

## Licencia

Uso personal y helpdesk. Libre para modificar y distribuir.
