# -*- coding: utf-8 -*-
"""
run_all.py
--------------------------------------------------------------------------------
Script orquestador: Ejecuta en orden los 5 scripts independientes de visualización
comparativa (Autopercepción vs Percepción Social).
Genera 5 archivos PNG individuales a 300 DPI en la carpeta outputs/.
--------------------------------------------------------------------------------
"""

import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

SCRIPTS = [
    "plot_brecha_sexo.py",
    "plot_brecha_ingresos.py",
    "plot_brecha_ideologia.py",
    "plot_brecha_edad.py",
    "plot_brecha_educacion.py"
]

def main():
    print("=" * 80)
    print("EJECUTANDO PIPELINE DE VISUALIZACIONES COMPARATIVAS (5 SCRIPTS INDEPENDIENTES)")
    print("=" * 80)

    # Localizar intérprete de python actual
    py_exec = sys.executable

    for script_name in SCRIPTS:
        script_path = BASE_DIR / script_name
        print(f"\n>>> Lanzando: {script_name}...")
        res = subprocess.run([py_exec, str(script_path)], capture_output=True, text=True)
        if res.returncode != 0:
            print(f"[ERROR] Falló la ejecución de {script_name}:")
            print(res.stderr)
            sys.exit(res.returncode)
        else:
            print(res.stdout.strip())

    print("\n" + "=" * 80)
    print("PIPELINE COMPLETADO CON ÉXITO")
    print(f"Los 5 PNGs individuales se han generado en: {(BASE_DIR / 'outputs').resolve()}")
    print("=" * 80)

if __name__ == "__main__":
    main()
