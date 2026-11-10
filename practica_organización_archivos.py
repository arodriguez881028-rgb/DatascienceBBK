import os
import shutil
from pathlib import Path
from datetime import datetime

# --- Tipos de archivo por categoría (según el enunciado) ---
doc_types = ('.doc', '.docx', '.txt', '.pdf', '.xls', '.ppt', '.xlsx', '.pptx')
img_types = ('.jpg', '.jpeg', '.png', '.svg', '.gif')
software_types = ('.exe', '.py', '.ipynb')

# Carpetas destino
CARPETAS = {
    "Imagenes": img_types,
    "Documentos": doc_types,
    "Software": software_types,
    # "Otros" recoge todo lo que no encaje en las anteriores
}

# Nombres que no procesamos (ocultos del sistema y carpetas destino)
IGNORAR = {"Thumbs.db", "desktop.ini", ".DS_Store"}


def obtener_categoria(extension: str) -> str:
    """Devuelve la carpeta destino según la extensión del archivo."""
    extension = extension.lower()
    for nombre, tipos in CARPETAS.items():
        if extension in tipos:
            return nombre
    return "Otros"


def crear_backup(carpeta: Path, archivos: list) -> Path | None:
    """
    Copia los archivos indicados a una carpeta _backup_<timestamp>.
    Devuelve la ruta del backup, o None si algo falla (para abortar).
    """
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    ruta_backup = carpeta / f"_backup_{timestamp}"
    ruta_backup.mkdir(exist_ok=True)

    print(f"\n💾 Creando copia de seguridad en: {ruta_backup.name}")
    errores = 0

    for archivo in archivos:
        try:
            shutil.copy2(archivo, ruta_backup / archivo.name)  # copy2 = preserva metadatos
        except Exception as e:
            print(f"  ⚠️  No se pudo copiar '{archivo.name}': {e}")
            errores += 1

    if errores:
        print(f"\n❌ Falló la copia de {errores} archivo(s). Se ABORTA el proceso "
              f"para no tocar los originales.")
        return None

    print(f"✅ Copia completada: {len(archivos)} archivo(s) respaldado(s).")
    return ruta_backup


def organizar_carpeta(ruta_carpeta: str) -> None:
    """Ordena los archivos de la carpeta en subcarpetas según su extensión."""
    carpeta = Path(ruta_carpeta)

    if not carpeta.is_dir():
        print(f"❌ La ruta '{ruta_carpeta}' no existe o no es una carpeta.")
        return

    # --- 1. Detectar archivos candidatos ---
    archivos_a_mover = []
    for elemento in carpeta.iterdir():
        if elemento.is_dir():                      # saltamos subcarpetas
            continue
        if elemento.name.startswith("."):          # saltamos ocultos
            continue
        if elemento.name in IGNORAR:               # saltamos basura del SO
            continue
        archivos_a_mover.append(elemento)

    if not archivos_a_mover:
        print("ℹ️  No hay archivos que ordenar. Nada que hacer.")
        return

    print(f"📋 Archivos detectados para ordenar: {len(archivos_a_mover)}")

    # --- 2. Copia de seguridad ANTES de tocar nada ---
    ruta_backup = crear_backup(carpeta, archivos_a_mover)
    if ruta_backup is None:
        return  # no se pudo respaldar todo → no movemos nada

    # --- 3. Crear carpetas destino (incluida "Otros") ---
    for nombre in list(CARPETAS.keys()) + ["Otros"]:
        (carpeta / nombre).mkdir(exist_ok=True)

    # --- 4. Mover los archivos ---
    contadores = {n: 0 for n in list(CARPETAS.keys()) + ["Otros"]}
    errores = 0

    for archivo in archivos_a_mover:
        categoria = obtener_categoria(archivo.suffix)
        destino = carpeta / categoria / archivo.name

        # Si ya existe un archivo con el mismo nombre, añadimos sufijo
        if destino.exists():
            base, ext = destino.stem, destino.suffix
            i = 1
            while destino.exists():
                destino = carpeta / categoria / f"{base}_{i}{ext}"
                i += 1

        try:
            shutil.move(str(archivo), str(destino))
            contadores[categoria] += 1
        except Exception as e:
            print(f"  ⚠️  No se pudo mover '{archivo.name}': {e}")
            errores += 1

    # --- 5. Resumen ---
    print("\n📁 Organización completada")
    print("-" * 40)
    for cat, num in contadores.items():
        print(f"  {cat:<12}: {num} archivo(s)")
    if errores:
        print(f"\n⚠️  {errores} archivo(s) no se pudieron mover.")
    print(f"\n🗄️  Copia de seguridad: {ruta_backup}")


if __name__ == "__main__":
    # Ajusta la ruta si lo necesitas:
    #   Windows: os.path.join(os.path.expanduser("~"), "Downloads")
    #   Linux/Mac: os.path.expanduser("~/Descargas")
    carpeta = os.path.expanduser("~/Descargas")

    print(f"🗂️  Organizando la carpeta: {carpeta}")
    organizar_carpeta(carpeta)
