import os
import sys
import shutil
import zipfile
import json
import hashlib
import subprocess
from pathlib import Path
from datetime import datetime, timedelta

# ─────────────────────────────────────────────
#  CONFIGURACION  (edita estos valores)
# ─────────────────────────────────────────────

CONFIG = {
    # Destino del backup (carpeta local o disco externo)
    "destino": r"D:\Backups",

    # Carpetas incluidas en el backup de carpetas / incremental
    "carpetas": [
        str(Path.home() / "Documents"),
        str(Path.home() / "Desktop"),
        str(Path.home() / "Pictures"),
    ],

    # Extensiones para el backup por tipo
    "extensiones": [
        ".py", ".js", ".ts", ".html", ".css",
        ".docx", ".xlsx", ".pptx", ".pdf",
        ".txt", ".md", ".json", ".csv",
        ".jpg", ".jpeg", ".png", ".gif",
        ".sql", ".db",
    ],

    # Raiz donde buscar en backup por extensiones
    "raiz_busqueda": str(Path.home()),

    # Carpetas que SIEMPRE se excluyen
    "excluir": [
        "node_modules", ".git", "__pycache__",
        "venv", ".venv", "Temp", "AppData",
        "$Recycle.Bin", "Windows",
    ],

    # Dias que se conservan los backups antes de limpiarlos
    "dias_retencion": 30,
}

HISTORIAL_FILE = Path(__file__).parent / "backup_historial.json"

# ─────────────────────────────────────────────
#  BANNER Y PANTALLA
# ─────────────────────────────────────────────

def limpiar_pantalla():
    os.system("cls")

def banner():
    limpiar_pantalla()
    print()
    print(r"  ██╗░░░░░░██████╗░░  ░██████╗██╗░░░██╗░██████╗███████╗███████╗███╗░░░███╗")
    print(r"  ██║░░░░░░██╔══██╗  ██╔════╝╚██╗░██╔╝██╔════╝╚══██╔══╝██╔════╝████╗░████║")
    print(r"  ██║░░░░░░██████╦╝  ╚█████╗░░╚████╔╝░╚█████╗░░░░██║░░░█████╗░░██╔████╔██║")
    print(r"  ██║░░░░░░██╔══██╗  ░╚═══██╗░░╚██╔╝░░░╚═══██╗░░░██║░░░██╔══╝░░██║╚██╔╝██║")
    print(r"  ███████╗██████╦╝  ██████╔╝░░░██║░░░██████╔╝░░░██║░░░███████╗██║░╚═╝░██║")
    print(r"  ╚══════╝╚═════╝░  ╚═════╝░░░░╚═╝░░░╚═════╝░░░░╚═╝░░░╚══════╝╚═╝░░░░░╚═╝")
    print()
    print("  ==================================================================")
    print("       Backup Manager  -  Herramientas LB SYSTEM  v2.0")
    print("  ==================================================================")
    print()

def imprimir_titulo(texto):
    banner()
    linea = "-" * (len(texto) + 4)
    print(f"  +{linea}+")
    print(f"  |  {texto}  |")
    print(f"  +{linea}+")
    print()

# ─────────────────────────────────────────────
#  UTILIDADES
# ─────────────────────────────────────────────

def formatear_tamano(bytes_val):
    for unidad in ["B", "KB", "MB", "GB"]:
        if bytes_val < 1024:
            return f"{bytes_val:.1f} {unidad}"
        bytes_val /= 1024
    return f"{bytes_val:.1f} TB"

def debe_excluir(ruta: Path) -> bool:
    return any(excl.lower() in str(ruta).lower() for excl in CONFIG["excluir"])

def cargar_historial() -> list:
    if HISTORIAL_FILE.exists():
        with open(HISTORIAL_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def guardar_historial(entrada: dict):
    historial = cargar_historial()
    historial.append(entrada)
    with open(HISTORIAL_FILE, "w", encoding="utf-8") as f:
        json.dump(historial, f, indent=2, ensure_ascii=False)

def crear_carpeta_destino(nombre_modo: str) -> Path:
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    carpeta = Path(CONFIG["destino"]) / f"{nombre_modo}_{timestamp}"
    carpeta.mkdir(parents=True, exist_ok=True)
    return carpeta

def copiar_archivo(origen: Path, destino: Path) -> bool:
    try:
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(origen, destino)
        return True
    except (PermissionError, OSError):
        return False

def hash_archivo(ruta: Path) -> str:
    h = hashlib.md5()
    try:
        with open(ruta, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        return h.hexdigest()
    except (PermissionError, OSError):
        return ""

def verificar_integridad(origen: Path, destino: Path) -> tuple:
    """Compara MD5 de origen vs destino. Retorna (ok, total, fallidos)."""
    total = 0
    fallidos = 0
    print("\n  Verificando integridad MD5...")
    for archivo_orig in origen.rglob("*"):
        if not archivo_orig.is_file():
            continue
        try:
            rel = archivo_orig.relative_to(origen)
        except ValueError:
            continue
        archivo_dest = destino / rel
        if not archivo_dest.exists():
            fallidos += 1
            total += 1
            continue
        if hash_archivo(archivo_orig) != hash_archivo(archivo_dest):
            fallidos += 1
        total += 1
    return total, fallidos

# ─────────────────────────────────────────────
#  MODO 1 — BACKUP POR CARPETAS
# ─────────────────────────────────────────────

def backup_carpetas():
    imprimir_titulo("MODO 1 -- Backup por Carpetas")

    carpetas = list(CONFIG["carpetas"])
    print("  Carpetas configuradas:")
    for i, c in enumerate(carpetas, 1):
        estado = "[OK]" if Path(c).exists() else "[X] no existe"
        print(f"    {i}. {c}  {estado}")

    print("\n  Agregar carpeta extra? (Enter para omitir)")
    extra = input("  Ruta: ").strip().strip('"')
    if extra and Path(extra).exists():
        carpetas.append(extra)

    verificar = input("\n  Verificar integridad MD5 al terminar? (s/n): ").strip().lower() == "s"

    destino = crear_carpeta_destino("carpetas")
    total_copiados = 0
    total_errores = 0
    total_bytes = 0

    print(f"\n  [>] Destino: {destino}\n")

    for carpeta_origen in carpetas:
        origen_path = Path(carpeta_origen)
        if not origen_path.exists():
            print(f"  [!] Carpeta no encontrada: {carpeta_origen}")
            continue
        nombre = origen_path.name
        print(f"  [+] {carpeta_origen}")
        for archivo in origen_path.rglob("*"):
            if archivo.is_file() and not debe_excluir(archivo):
                dest_archivo = destino / nombre / archivo.relative_to(origen_path)
                if copiar_archivo(archivo, dest_archivo):
                    total_bytes += archivo.stat().st_size
                    total_copiados += 1
                else:
                    total_errores += 1

    if verificar and total_copiados > 0:
        fallos_md5 = 0
        for carpeta_origen in carpetas:
            origen_path = Path(carpeta_origen)
            if not origen_path.exists():
                continue
            dest_sub = destino / origen_path.name
            _, f = verificar_integridad(origen_path, dest_sub)
            fallos_md5 += f
        if fallos_md5 == 0:
            print("  [OK] Integridad MD5: todos los archivos son correctos.")
        else:
            print(f"  [!] Integridad MD5: {fallos_md5} archivo(s) con diferencias.")

    _resumen_y_guardar("carpetas", destino, total_copiados, total_errores, total_bytes)

# ─────────────────────────────────────────────
#  MODO 2 — BACKUP INCREMENTAL
# ─────────────────────────────────────────────

def backup_incremental():
    imprimir_titulo("MODO 2 -- Backup Incremental (solo cambios)")

    historial = cargar_historial()
    previos = [h for h in historial if h.get("modo") in ("carpetas", "incremental", "zip")]

    ultimo_ts = None
    if previos:
        ultimo = previos[-1]
        ultimo_ts = datetime.fromisoformat(ultimo["fecha"])
        print(f"  [i] Ultimo backup: {ultimo['fecha']}")
        print(f"      Solo se copiaran archivos modificados despues de esa fecha.\n")
    else:
        print("  [!] No hay backup anterior. Se hara backup completo como base.\n")

    destino = crear_carpeta_destino("incremental")
    total_copiados = total_omitidos = total_errores = total_bytes = 0

    print(f"  [>] Destino: {destino}\n")

    for carpeta_origen in CONFIG["carpetas"]:
        origen_path = Path(carpeta_origen)
        if not origen_path.exists():
            continue
        nombre = origen_path.name
        for archivo in origen_path.rglob("*"):
            if not archivo.is_file() or debe_excluir(archivo):
                continue
            if ultimo_ts:
                mod = datetime.fromtimestamp(archivo.stat().st_mtime)
                if mod <= ultimo_ts:
                    total_omitidos += 1
                    continue
            dest_archivo = destino / nombre / archivo.relative_to(origen_path)
            if copiar_archivo(archivo, dest_archivo):
                total_bytes += archivo.stat().st_size
                total_copiados += 1
            else:
                total_errores += 1

    print(f"  [>>] Archivos sin cambios omitidos: {total_omitidos:,}")
    _resumen_y_guardar("incremental", destino, total_copiados, total_errores, total_bytes)

# ─────────────────────────────────────────────
#  MODO 3 — BACKUP POR EXTENSIONES
# ─────────────────────────────────────────────

def backup_extensiones():
    imprimir_titulo("MODO 3 -- Backup por Extensiones")

    print("  Extensiones configuradas:")
    print("  " + "  ".join(CONFIG["extensiones"]))
    print("\n  Agregar extensiones extra? (ej: .mp4 .zip) o Enter para omitir")
    extra_ext = input("  Extensiones: ").strip().lower().split()
    extensiones = set(CONFIG["extensiones"]) | set(extra_ext)

    print(f"\n  [?] Buscando en: {CONFIG['raiz_busqueda']}")
    print("  (Puede tardar unos segundos...)\n")

    destino = crear_carpeta_destino("extensiones")
    total_copiados = total_errores = total_bytes = 0
    raiz = Path(CONFIG["raiz_busqueda"])

    for archivo in raiz.rglob("*"):
        if not archivo.is_file() or debe_excluir(archivo):
            continue
        if archivo.suffix.lower() not in extensiones:
            continue
        try:
            rel = archivo.relative_to(raiz)
        except ValueError:
            rel = Path(archivo.name)
        if copiar_archivo(archivo, destino / rel):
            total_bytes += archivo.stat().st_size
            total_copiados += 1
            if total_copiados % 100 == 0:
                print(f"  -> {total_copiados} archivos copiados ({formatear_tamano(total_bytes)})...")
        else:
            total_errores += 1

    _resumen_y_guardar("extensiones", destino, total_copiados, total_errores, total_bytes)

# ─────────────────────────────────────────────
#  MODO 4 — BACKUP ZIP COMPRIMIDO
# ─────────────────────────────────────────────

def backup_zip():
    imprimir_titulo("MODO 4 -- Backup ZIP Comprimido")

    print("  Carpetas que se incluiran en el ZIP:")
    for i, c in enumerate(CONFIG["carpetas"], 1):
        estado = "[OK]" if Path(c).exists() else "[X] no existe"
        print(f"    {i}. {c}  {estado}")

    print("\n  Agregar carpeta extra? (Enter para omitir)")
    extra = input("  Ruta: ").strip().strip('"')
    carpetas = list(CONFIG["carpetas"])
    if extra and Path(extra).exists():
        carpetas.append(extra)

    verificar = input("\n  Verificar integridad MD5 al terminar? (s/n): ").strip().lower() == "s"

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    dest_dir = Path(CONFIG["destino"])
    dest_dir.mkdir(parents=True, exist_ok=True)
    zip_path = dest_dir / f"backup_zip_{timestamp}.zip"

    print(f"\n  [>] Archivo ZIP: {zip_path}\n")
    print("  Comprimiendo archivos...")

    total_copiados = total_errores = total_bytes = 0
    hashes_origen = {}

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for carpeta_origen in carpetas:
            origen_path = Path(carpeta_origen)
            if not origen_path.exists():
                print(f"  [!] No encontrada: {carpeta_origen}")
                continue
            nombre = origen_path.name
            print(f"  [+] {carpeta_origen}")
            for archivo in origen_path.rglob("*"):
                if not archivo.is_file() or debe_excluir(archivo):
                    continue
                try:
                    rel = archivo.relative_to(origen_path.parent)
                    arcname = str(Path(nombre) / archivo.relative_to(origen_path))
                    zf.write(archivo, arcname)
                    sz = archivo.stat().st_size
                    total_bytes += sz
                    total_copiados += 1
                    if verificar:
                        hashes_origen[arcname] = hash_archivo(archivo)
                    if total_copiados % 200 == 0:
                        print(f"  -> {total_copiados} archivos ({formatear_tamano(total_bytes)})...")
                except (PermissionError, OSError):
                    total_errores += 1

    zip_size = zip_path.stat().st_size
    ratio = (1 - zip_size / total_bytes) * 100 if total_bytes > 0 else 0
    print(f"\n  Tamano original : {formatear_tamano(total_bytes)}")
    print(f"  Tamano ZIP      : {formatear_tamano(zip_size)}")
    print(f"  Compresion      : {ratio:.1f}% de ahorro")

    if verificar and hashes_origen:
        print("\n  Verificando integridad MD5 dentro del ZIP...")
        fallos = 0
        with zipfile.ZipFile(zip_path, "r") as zf:
            for arcname, hash_orig in hashes_origen.items():
                try:
                    data = zf.read(arcname)
                    hash_zip = hashlib.md5(data).hexdigest()
                    if hash_orig != hash_zip:
                        fallos += 1
                except Exception:
                    fallos += 1
        if fallos == 0:
            print("  [OK] Integridad MD5: todos los archivos son correctos.")
        else:
            print(f"  [!] Integridad MD5: {fallos} archivo(s) con diferencias.")

    _resumen_y_guardar("zip", Path(zip_path), total_copiados, total_errores, zip_size)

# ─────────────────────────────────────────────
#  MODO 5 — RESTAURAR BACKUP
# ─────────────────────────────────────────────

def restaurar_backup():
    imprimir_titulo("MODO 5 -- Restaurar Backup")

    destino_base = Path(CONFIG["destino"])
    if not destino_base.exists():
        print(f"  [!] La carpeta de backups no existe: {destino_base}")
        input("\n  Enter para volver al menu...")
        return

    # Listar backups disponibles (carpetas y ZIPs)
    backups = []
    for item in sorted(destino_base.iterdir(), reverse=True):
        if item.is_dir() or (item.is_file() and item.suffix == ".zip"):
            backups.append(item)

    if not backups:
        print("  No se encontraron backups en la carpeta destino.")
        input("\n  Enter para volver al menu...")
        return

    print(f"  Backups disponibles en: {destino_base}\n")
    print(f"  {'#':<4} {'Nombre':<45} {'Tipo':<8} Tamano")
    print("  " + "-" * 70)
    for i, b in enumerate(backups[:20], 1):
        tipo = "ZIP" if b.suffix == ".zip" else "DIR"
        try:
            if b.is_dir():
                tam = sum(f.stat().st_size for f in b.rglob("*") if f.is_file())
            else:
                tam = b.stat().st_size
        except OSError:
            tam = 0
        print(f"  {i:<4} {b.name:<45} {tipo:<8} {formatear_tamano(tam)}")

    print()
    try:
        num = int(input("  Elegir numero de backup a restaurar (0 para cancelar): ").strip())
    except ValueError:
        num = 0

    if num == 0 or num > len(backups):
        print("  Cancelado.")
        input("\n  Enter para volver al menu...")
        return

    backup_elegido = backups[num - 1]

    print(f"\n  Backup seleccionado: {backup_elegido.name}")
    print("\n  Destino de restauracion:")
    print("    1. Restaurar en ubicacion original")
    print("    2. Restaurar en una carpeta personalizada")
    opcion = input("\n  Opcion (1/2): ").strip()

    if opcion == "2":
        dest_restaurar = input("  Ruta de destino: ").strip().strip('"')
        dest_restaurar = Path(dest_restaurar)
    else:
        dest_restaurar = None  # se usa la ruta original de cada archivo

    print(f"\n  Restaurando archivos...")
    total_restaurados = total_errores = 0

    if backup_elegido.suffix == ".zip":
        # Restaurar desde ZIP
        with zipfile.ZipFile(backup_elegido, "r") as zf:
            for member in zf.infolist():
                if dest_restaurar:
                    destino_archivo = dest_restaurar / member.filename
                else:
                    destino_archivo = Path(CONFIG["destino"]).parent / member.filename
                try:
                    destino_archivo.parent.mkdir(parents=True, exist_ok=True)
                    with zf.open(member) as src, open(destino_archivo, "wb") as dst:
                        shutil.copyfileobj(src, dst)
                    total_restaurados += 1
                except (OSError, PermissionError):
                    total_errores += 1
    else:
        # Restaurar desde carpeta
        for archivo in backup_elegido.rglob("*"):
            if not archivo.is_file():
                continue
            rel = archivo.relative_to(backup_elegido)
            if dest_restaurar:
                destino_archivo = dest_restaurar / rel
            else:
                # Intentar reconstruir ruta original desde el nombre de la carpeta del backup
                destino_archivo = Path(CONFIG["destino"]).parent / rel
            try:
                destino_archivo.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(archivo, destino_archivo)
                total_restaurados += 1
            except (OSError, PermissionError):
                total_errores += 1

    print(f"\n  {'='*45}")
    print(f"  [OK] Restauracion completada")
    print(f"  [#] Archivos restaurados : {total_restaurados:,}")
    if total_errores:
        print(f"  [!] Errores              : {total_errores}")
    print(f"  [>] Destino              : {dest_restaurar or 'ruta original'}")
    print(f"  {'='*45}")
    input("\n  Enter para volver al menu...")

# ─────────────────────────────────────────────
#  MODO 6 — LIMPIAR BACKUPS VIEJOS
# ─────────────────────────────────────────────

def limpiar_backups_viejos():
    imprimir_titulo("MODO 6 -- Limpiar Backups Viejos")

    dias = CONFIG["dias_retencion"]
    destino_base = Path(CONFIG["destino"])

    if not destino_base.exists():
        print(f"  [!] La carpeta de backups no existe: {destino_base}")
        input("\n  Enter para volver al menu...")
        return

    limite = datetime.now() - timedelta(days=dias)
    print(f"  Se eliminaran backups anteriores al: {limite.strftime('%Y-%m-%d')}")
    print(f"  (Retencion configurada: {dias} dias)\n")

    candidatos = []
    for item in destino_base.iterdir():
        if not (item.is_dir() or (item.is_file() and item.suffix == ".zip")):
            continue
        try:
            mod = datetime.fromtimestamp(item.stat().st_mtime)
            if mod < limite:
                if item.is_dir():
                    tam = sum(f.stat().st_size for f in item.rglob("*") if f.is_file())
                else:
                    tam = item.stat().st_size
                candidatos.append((item, mod, tam))
        except OSError:
            continue

    if not candidatos:
        print("  [OK] No hay backups viejos para eliminar.")
        input("\n  Enter para volver al menu...")
        return

    print(f"  Backups a eliminar ({len(candidatos)}):\n")
    total_a_liberar = 0
    for item, mod, tam in candidatos:
        tipo = "ZIP" if item.suffix == ".zip" else "DIR"
        print(f"    [{tipo}] {item.name}  -  {mod.strftime('%Y-%m-%d')}  -  {formatear_tamano(tam)}")
        total_a_liberar += tam

    print(f"\n  Espacio a liberar: {formatear_tamano(total_a_liberar)}")
    confirmar = input("\n  Confirmar eliminacion? (s/n): ").strip().lower()

    if confirmar != "s":
        print("  Cancelado.")
        input("\n  Enter para volver al menu...")
        return

    eliminados = 0
    errores = 0
    for item, _, _ in candidatos:
        try:
            if item.is_dir():
                shutil.rmtree(item)
            else:
                item.unlink()
            eliminados += 1
            print(f"  [OK] Eliminado: {item.name}")
        except OSError as e:
            errores += 1
            print(f"  [!] Error al eliminar {item.name}: {e}")

    print(f"\n  {'='*45}")
    print(f"  [OK] Limpieza completada")
    print(f"  [#] Backups eliminados  : {eliminados}")
    print(f"  [=] Espacio liberado    : {formatear_tamano(total_a_liberar)}")
    if errores:
        print(f"  [!] Errores             : {errores}")
    print(f"  {'='*45}")
    input("\n  Enter para volver al menu...")

# ─────────────────────────────────────────────
#  MODO 7 — PROGRAMAR CON TASK SCHEDULER
# ─────────────────────────────────────────────

def programar_backup():
    imprimir_titulo("MODO 7 -- Programar Backup Automatico")

    print("  Frecuencias disponibles:")
    print("    1. Diario")
    print("    2. Semanal (lunes)")
    print("    3. Al iniciar sesion")
    print()
    opcion_frec = input("  Frecuencia (1-3): ").strip()
    frecuencias = {"1": "DAILY", "2": "WEEKLY", "3": "ONLOGON"}
    frecuencia = frecuencias.get(opcion_frec, "DAILY")
    hora = input("  Hora (HH:MM, ej: 22:00): ").strip() or "22:00"

    print("\n  Modo de backup a programar:")
    print("    1. Carpetas predefinidas")
    print("    2. Incremental")
    print("    3. Por extensiones")
    print("    4. ZIP comprimido")
    modo_num = input("  Modo (1-4): ").strip()
    modos_map = {"1": "carpetas", "2": "incremental", "3": "extensiones", "4": "zip"}
    modo_elegido = modos_map.get(modo_num, "incremental")

    script_path = Path(__file__).resolve()
    python_exe = sys.executable
    nombre_tarea = f"BackupManager_{modo_elegido}"
    comando = f'"{python_exe}" "{script_path}" --auto {modo_elegido}'

    if frecuencia == "ONLOGON":
        cmd = ["schtasks", "/Create", "/F", "/TN", nombre_tarea, "/TR", comando, "/SC", "ONLOGON"]
    else:
        cmd = ["schtasks", "/Create", "/F", "/TN", nombre_tarea, "/TR", comando,
               "/SC", frecuencia, "/ST", hora]

    print(f"\n  Registrando tarea '{nombre_tarea}'...")
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"  [OK] Tarea programada exitosamente!")
            print(f"       Frecuencia : {frecuencia} / Hora: {hora}")
            print(f"       Modo backup: {modo_elegido}")
            print(f"  [i]  Ver en: Inicio -> Programador de tareas -> {nombre_tarea}")
        else:
            print(f"  [!] Error: {result.stderr}")
            print("  [TIP] Ejecuta como Administrador para programar tareas.")
    except FileNotFoundError:
        print("  [!] No se encontro schtasks. Verifica que estes en Windows.")

    input("\n  Enter para volver al menu...")

# ─────────────────────────────────────────────
#  MODO 8 — HISTORIAL
# ─────────────────────────────────────────────

def ver_historial():
    imprimir_titulo("MODO 8 -- Historial de Backups")

    historial = cargar_historial()
    if not historial:
        print("  (No hay backups registrados todavia.)\n")
    else:
        print(f"  Total de backups registrados: {len(historial)}\n")
        print(f"  {'#':<4} {'Fecha':<22} {'Modo':<14} {'Archivos':<10} {'Tamano':<12} Estado")
        print("  " + "-" * 72)
        for i, h in enumerate(historial[-20:], 1):
            estado = "[OK]" if h["errores"] == 0 else f"[!] {h['errores']} err"
            print(
                f"  {i:<4} {h['fecha']:<22} {h['modo']:<14} "
                f"{h['archivos_copiados']:<10} {formatear_tamano(h['bytes_totales']):<12} {estado}"
            )
        print()

    input("  Enter para volver al menu...")

# ─────────────────────────────────────────────
#  RESUMEN Y GUARDADO
# ─────────────────────────────────────────────

def _resumen_y_guardar(modo, destino, copiados, errores, bytes_val):
    fecha = datetime.now().isoformat(timespec="seconds")
    print(f"\n  {'='*45}")
    print(f"  [OK] Backup completado")
    print(f"  Fecha        : {fecha}")
    print(f"  Destino      : {destino}")
    print(f"  Archivos     : {copiados:,}")
    print(f"  Tamano total : {formatear_tamano(bytes_val)}")
    if errores:
        print(f"  [!] Errores  : {errores} (sin permisos o en uso)")
    print(f"  {'='*45}\n")

    guardar_historial({
        "fecha": fecha,
        "modo": modo,
        "destino": str(destino),
        "archivos_copiados": copiados,
        "bytes_totales": bytes_val,
        "errores": errores,
    })
    input("  Enter para volver al menu...")

# ─────────────────────────────────────────────
#  MENU PRINCIPAL
# ─────────────────────────────────────────────

ACCIONES = {
    "1": backup_carpetas,
    "2": backup_incremental,
    "3": backup_extensiones,
    "4": backup_zip,
    "5": restaurar_backup,
    "6": limpiar_backups_viejos,
    "7": programar_backup,
    "8": ver_historial,
}

def main():
    # Modo automatico desde Task Scheduler
    if len(sys.argv) == 3 and sys.argv[1] == "--auto":
        modo = sys.argv[2]
        accion = {
            "carpetas": backup_carpetas,
            "incremental": backup_incremental,
            "extensiones": backup_extensiones,
            "zip": backup_zip,
        }.get(modo)
        if accion:
            accion()
        return

    while True:
        banner()
        print("  +--------------------------------------------------+")
        print("  |              MENU DE BACKUP                      |")
        print("  +--------------------------------------------------+")
        print("  |   [1]  Backup por carpetas predefinidas          |")
        print("  |   [2]  Backup incremental  (solo cambios)        |")
        print("  |   [3]  Backup por extensiones de archivo         |")
        print("  |   [4]  Backup ZIP comprimido                     |")
        print("  |   [5]  Restaurar backup anterior                 |")
        print("  |   [6]  Limpiar backups viejos                    |")
        print("  |   [7]  Programar backup automatico               |")
        print("  |   [8]  Ver historial de backups                  |")
        print("  |   [0]  Salir                                     |")
        print("  +--------------------------------------------------+")
        print()
        print(f"  [=] Destino: {CONFIG['destino']}")
        print()
        opcion = input("  Elegir opcion [0-8]: ").strip()

        if opcion == "0":
            banner()
            print("  Gracias por usar LB SYSTEM.")
            print("  Recorda reiniciar si aplicaste cambios.\n")
            break
        elif opcion in ACCIONES:
            ACCIONES[opcion]()
        else:
            print("\n  [!] Opcion invalida.")
            input("  Enter para continuar...")

if __name__ == "__main__":
    main()
